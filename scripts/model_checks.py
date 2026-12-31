"""Result checks used by ``course_setup.py check`` after the first model runs.

These readers confirm that the Beaver Creek and Davis runs produced the expected
datasets, units, dimensions and finite values. They are setup checks, not lesson
solutions. Lesson scripts are written by the agent during each lesson.
"""

from __future__ import annotations

import re
from pathlib import Path

import geopandas as gpd
import h5py
import numpy as np
import pandas as pd
from ras_commander import HdfResultsPlan, HdfXsec

PROFILE_NAME = "May '74 flood"
GRAVITY_FTPS2 = 32.2
BLOCKS = "Results/Unsteady/Output/Output Blocks"
DSS = f"{BLOCKS}/DSS Hydrograph Output/Unsteady Time Series"
BASE = f"{BLOCKS}/Base Output/Unsteady Time Series"
PIPE_ATTRS = "Geometry/Pipe Conduits/Attributes"
NODE_ATTRS = "Geometry/Pipe Nodes/Attributes"
NODE_INDICES = "Geometry/Pipe Networks/Davis/Node Indices"
CONDUIT_INDICES = "Geometry/Pipe Networks/Davis/Conduit Indices"
PIPE_FLOW = f"{DSS}/Pipe Networks/Davis/Pipes/Pipe Flow DS"
NODE_WSE = f"{DSS}/Pipe Networks/Davis/Nodes/Water Surface"
BOUNDARY = f"{DSS}/2D Flow Areas/DS Channel/Boundary Conditions/DS Normal"
INLET_FLOW = f"{DSS}/Pipe Networks/Davis/Nodes/Top + Side Inlet Flow"
PUMP_RESULTS = f"{DSS}/Pumping Stations/Pump Station #1/Structure Variables"
VARIABLES = {
    "pipe_flow_cfs": ("Pipe 67 downstream discharge", "cfs"),
    "node_wse_ft": ("Upstream node O14-DMH047 water surface", "ft"),
    "boundary_flow_cfs": ("DS Normal boundary outflow", "cfs"),
    "boundary_wse_ft": ("DS Normal boundary water surface", "ft"),
}


def decode(value: object) -> str:
    return value.decode().strip() if isinstance(value, bytes) else str(value).strip()


def unique_index(records: np.ndarray, name: str) -> int:
    indices = [
        i
        for i, row in enumerate(records)
        if decode(row["Name"]) == name and decode(row["System Name"]) == "Davis"
    ]
    if len(indices) != 1:
        raise ValueError(f"Expected exactly one Davis record for {name}; found {len(indices)}.")
    return indices[0]


def network_indices(hdf: h5py.File, path: str, records: np.ndarray) -> np.ndarray:
    """Read the explicit result-column to global-geometry index map."""
    if path not in hdf:
        raise ValueError(f"Missing network index map: {path}")
    indices = hdf[path][:]
    if (
        indices.ndim != 1
        or not np.issubdtype(indices.dtype, np.integer)
        or not len(indices)
        or len(np.unique(indices)) != len(indices)
        or np.any(indices < 0)
        or np.any(indices >= len(records))
    ):
        raise ValueError(f"Invalid network index map: {path}")
    if any(decode(records[int(index)]["System Name"]) != "Davis" for index in indices):
        raise ValueError(f"Network map refers to another system: {path}")
    return indices


def result_column(indices: np.ndarray, geometry_index: int) -> int:
    """Invert a validated map for one selected geometry record."""
    columns = np.flatnonzero(indices == geometry_index)
    if len(columns) != 1:
        raise ValueError(f"Geometry index {geometry_index} is absent from the network map.")
    return int(columns[0])


def read_series(path: Path, seconds: int) -> tuple[pd.DataFrame, dict]:
    """Validate identifiers, units, time axes and finite values before extraction."""
    with h5py.File(path, "r") as hdf:
        if decode(hdf.attrs["Units System"]) != "US Customary":
            raise ValueError("This lesson requires US Customary output.")
        pipes = hdf[PIPE_ATTRS][:]
        nodes = hdf[NODE_ATTRS][:]
        conduit_indices = network_indices(hdf, CONDUIT_INDICES, pipes)
        node_indices = network_indices(hdf, NODE_INDICES, nodes)
        pipe_index = unique_index(pipes, "67")
        node_name = decode(pipes[pipe_index]["US Node"])
        if node_name != "O14-DMH047":
            raise ValueError(f"Unexpected Pipe 67 upstream node: {node_name}")
        node_index = unique_index(nodes, node_name)
        pipe_column = result_column(conduit_indices, pipe_index)
        node_column = result_column(node_indices, node_index)
        time_seconds = hdf[f"{DSS}/Time"][:] * 86400
        rounded = np.rint(time_seconds).astype(np.int64)
        if not np.allclose(time_seconds, rounded, atol=1e-5, rtol=0):
            raise ValueError("Time values are not whole seconds as expected.")
        if not np.array_equal(rounded, np.arange(0, 36 * 3600 + 1, seconds)):
            raise ValueError(f"Incomplete simulation or unexpected reporting interval: {path}")
        dates = [decode(value) for value in hdf[f"{DSS}/Time Date Stamp"][:]]
        timestamps = pd.to_datetime(dates, format="%d%b%Y %H:%M:%S")
        if not np.array_equal((timestamps - timestamps[0]).total_seconds(), rounded):
            raise ValueError("Date stamps do not agree with this output block's numeric times.")
        if hdf[PIPE_FLOW].shape != (len(rounded), len(conduit_indices)):
            raise ValueError("Pipe result dimensions do not match time and geometry identifiers.")
        if hdf[NODE_WSE].shape != (len(rounded), len(node_indices)):
            raise ValueError("Node result dimensions do not match time and geometry identifiers.")
        if decode(hdf[PIPE_FLOW].attrs["Units"]) != "ft^3/s":
            raise ValueError("Unexpected pipe discharge unit.")
        if decode(hdf[NODE_WSE].attrs["Units"]) != "ft":
            raise ValueError("Unexpected node stage unit.")
        boundary_columns = [decode(value) for value in hdf[BOUNDARY].attrs["Columns"]]
        if boundary_columns != ["Stage", "Flow"]:
            raise ValueError(f"Unexpected boundary columns: {boundary_columns}")
        if (decode(hdf[BOUNDARY].attrs["Flow"]), decode(hdf[BOUNDARY].attrs["Stage"])) != (
            "cfs",
            "ft",
        ):
            raise ValueError("Unexpected boundary units.")
        frame = pd.DataFrame(
            {
                "time_seconds": rounded,
                "elapsed_hours": rounded / 3600,
                "timestamp": timestamps,
                "pipe_flow_cfs": hdf[PIPE_FLOW][:, pipe_column],
                "node_wse_ft": hdf[NODE_WSE][:, node_column],
                "boundary_flow_cfs": hdf[BOUNDARY][:, 1],
                "boundary_wse_ft": hdf[BOUNDARY][:, 0],
            }
        )
        if not np.isfinite(frame[list(VARIABLES)].to_numpy()).all():
            raise ValueError("A selected result contains a non-finite value.")
        messages = decode(hdf["Results/Summary/Compute Messages (text)"][0]).replace("\r", "")
        if "Finished Unsteady Flow Simulation" not in messages:
            raise ValueError("The computation messages do not confirm a finished simulation.")
        if re.search(r"(?i)aborted|unstable|fatal|error loading|error determining", messages):
            raise ValueError("The computation messages contain a run failure; inspect them.")
        error = re.search(r"Overall Volume Accounting Error as percentage:\s*([-\d.]+)", messages)
        if error is None:
            raise ValueError("No overall volume accounting error was found.")
        base_seconds = hdf[f"{BASE}/Time"][:] * 86400
        if not np.allclose(np.diff(base_seconds), 600, atol=1e-5, rtol=0):
            raise ValueError("The mapping interval changed.")
        computation_seconds = hdf[f"{DSS}/Time Step"][:]
        if not np.all(computation_seconds == 12):
            raise ValueError("The HDF records a different computation step.")
        corrections = {
            area: float(
                np.max(
                    hdf[
                        f"{BLOCKS}/Base Output/Summary Output/2D Flow Areas/{area}/"
                        "Cell Maximum Water Surface Error"
                    ][0]
                )
            )
            for area in ["area2", "DS Channel"]
        }
        geometry = [
            {"name": decode(row["Name"]), "computational_cells": int(row["Cell Count"])}
            for row in hdf["Geometry/2D Flow Areas/Attributes"][:]
        ]
        details = {
            "hdf": str(path),
            "version": decode(hdf.attrs["File Version"]),
            "geometry": geometry,
            "pipe_index_zero_based": pipe_index,
            "node_index_zero_based": node_index,
            "pipe_result_column_zero_based": pipe_column,
            "node_result_column_zero_based": node_column,
            "network_index_maps": {
                CONDUIT_INDICES: conduit_indices.tolist(),
                NODE_INDICES: node_indices.tolist(),
            },
            "pipe_us_node": node_name,
            "pipe_ds_node": decode(pipes[pipe_index]["DS Node"]),
            "pipe_shape": decode(pipes[pipe_index]["Shape"]),
            "pipe_rise_ft": float(pipes[pipe_index]["Rise"]),
            "pipe_us_invert_ft": float(pipes[pipe_index]["US Elevation"]),
            "hydrograph_rows": len(frame),
            "mapping_rows": len(base_seconds),
            "overall_volume_error_percent": float(error[1]),
            "recorded_computation_step_seconds": 12,
            "maximum_2d_water_surface_correction_ft": corrections,
            "compute_messages": messages,
        }
        return frame, details


def normalize_text(values: pd.Series) -> pd.Series:
    """Normalize HEC-RAS fixed-width strings for reliable joins."""
    return values.astype(str).str.strip()


def extract_cross_sections(
    plan_hdf: Path, profile_name: str
) -> tuple[gpd.GeoDataFrame, gpd.GeoDataFrame, str, str]:
    """Join steady results to cross-section cut lines using RAS Commander."""
    all_results = HdfResultsPlan.get_steady_results(plan_hdf)
    profile_results = all_results.loc[all_results["profile"] == profile_name].copy()
    if profile_results.empty:
        available = ", ".join(sorted(all_results["profile"].unique()))
        raise ValueError(f"Profile {profile_name!r} was not found. Available profiles: {available}")

    # HEC-RAS 7.0.1 does not write Froude # Channel into this plan HDF.
    # Use the standard open-channel definition with the matching channel
    # velocity and hydraulic depth supplied by RAS Commander.
    # RAS Commander 0.123.0: `hydraulic_depth` is Hydraulic Depth Channel.
    # `max_depth` is Maximum Depth Total and must not be used here.
    computed_froude = profile_results["velocity"] / np.sqrt(
        GRAVITY_FTPS2 * profile_results["hydraulic_depth"]
    )
    profile_results["froude_no"] = profile_results["froude"].fillna(computed_froude)

    cross_sections = HdfXsec.get_cross_sections(plan_hdf)
    if cross_sections.empty:
        raise ValueError(f"No cross-section cut lines were found in {plan_hdf}")
    centerlines = HdfXsec.get_river_centerlines(plan_hdf)

    results_for_join = profile_results.rename(
        columns={"river": "River", "reach": "Reach", "node_id": "RS"}
    )
    for column in ("River", "Reach", "RS"):
        cross_sections[column] = normalize_text(cross_sections[column])
        results_for_join[column] = normalize_text(results_for_join[column])

    joined = cross_sections[["River", "Reach", "RS", "geometry"]].merge(
        results_for_join[["River", "Reach", "RS", "profile", "wsel", "velocity", "froude_no"]],
        on=["River", "Reach", "RS"],
        how="left",
        validate="one_to_one",
    )
    if joined[["wsel", "velocity", "froude_no"]].isna().any().any():
        missing = joined.loc[joined["wsel"].isna(), "RS"].tolist()
        raise ValueError(f"Results did not join to cross sections: {missing}")

    output = gpd.GeoDataFrame(
        {
            "river": joined["River"],
            "reach": joined["Reach"],
            "xs_station": joined["RS"],
            "profile": joined["profile"],
            "wse_ft": joined["wsel"],
            "vel_fps": joined["velocity"],
            "froude_no": joined["froude_no"],
            "geometry": joined["geometry"],
        },
        geometry="geometry",
        crs=cross_sections.crs,
    )
    ras_version = "not recorded"
    units_system = "not recorded"
    with h5py.File(plan_hdf, "r") as hdf:
        raw_version = hdf.attrs.get("File Version", b"not recorded")
        raw_units = hdf.attrs.get("Units System", b"not recorded")
        ras_version = (
            raw_version.decode("utf-8") if isinstance(raw_version, bytes) else str(raw_version)
        )
        units_system = raw_units.decode("utf-8") if isinstance(raw_units, bytes) else str(raw_units)
    return output, centerlines, ras_version, units_system
