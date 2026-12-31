"""Build the Lesson 00 download from complete local USACE projects. Never start HEC-RAS."""

import argparse
import hashlib
import json
import shutil
from datetime import datetime
from pathlib import Path
from uuid import uuid4
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from scripts.course_setup import DEFAULT_RAS_EXE
from scripts.package_course_models import (
    MODELS,
    REPO,
    check_model_files,
    file_hashes,
    prune_mapper,
    sha256,
)

STUDENT = REPO / "student"
NAME = "HEC-RAS-Course"
ROOT_FILES = ("README.md", "AGENTS.md", "Course.ps1", "requirements.txt")
OUTLET = Path("BlueNobCanyon/gis/outlet.shp")
OUTLET_FILES = [OUTLET.with_suffix(ext) for ext in (".shp", ".shx", ".dbf", ".prj", ".cpg")]
MODELS_TO_COPY = {
    "Critical Creek": {
        "directory": "Example_Projects_7_0/Applications Guide/Example 1 - Critical Creek",
        "files": ["CRITCREK.prj", "CRITCREK.p01", "CRITCREK.g01", "CRITCREK.F01"],
    },
    "Davis": MODELS["davis"],
}


def select_critical(folder):
    from ras_commander import RasPlan, init_ras_project

    project = folder / "CRITCREK.prj"
    original = project.read_bytes().splitlines()
    ras = init_ras_project(
        project,
        str(DEFAULT_RAS_EXE),
        ras_object="new",
        load_results_summary=False,
        hide_intro=True,
        accept_tcu=False,
    )
    RasPlan.delete_plan("02", ras_object=ras)
    RasPlan.delete_geom("02", ras_object=ras)
    RasPlan.delete_steady("02", ras_object=ras)
    omit = {b"Plan File=p02", b"Geom File=g02", b"Flow File=f02"}
    if not omit.issubset(original) or project.read_bytes().splitlines() != [
        line for line in original if line not in omit
    ]:
        raise ValueError("Unexpected change in CRITCREK.prj")


def prepare(work, outlet):
    selected = work / "selected"
    davis = json.loads((REPO / "docs/model_inputs_release.json").read_text(encoding="utf-8"))
    expected = next(
        p["package_metadata"]["files"]
        for p in davis["packages"]
        if p["package_metadata"]["model"] == "davis"
    )
    for name, spec in MODELS_TO_COPY.items():
        source = REPO / "data" / spec["directory"]
        original = file_hashes(source)
        copy = work / "complete" / name
        shutil.copytree(source, copy)
        if file_hashes(copy) != original:
            raise ValueError(f"Copy differs from source for {name}")
        if name == "Critical Creek":
            select_critical(copy)
        folder = selected / name
        for filename in spec["files"]:
            target = folder / filename
            target.parent.mkdir(exist_ok=True, parents=True)
            shutil.copy2(copy / filename, target)
        if name == "Davis":
            prune_mapper(folder / "DavisStormSystem.rasmap")
            if file_hashes(folder) != expected:
                raise ValueError("Davis inputs differ from the checked v0.1.1 selection")
        else:
            for filename, digest in file_hashes(folder).items():
                if filename != "CRITCREK.prj" and original[filename] != digest:
                    raise ValueError(f"Unexpected change in {filename}")
        check_model_files(folder, spec)
        if file_hashes(source) != original:
            raise ValueError(f"Source changed during packaging for {name}")
        (work / f"{name}-source.json").write_text(json.dumps(original, indent=2), encoding="utf-8")
    (selected / OUTLET.parent).mkdir(parents=True)
    for relative in OUTLET_FILES:
        source = outlet.with_suffix(relative.suffix)
        shutil.copy2(source, selected / relative)
        if sha256(source) != sha256(selected / relative):
            raise ValueError(f"Outlet copy differs from {source}")
    hashes = file_hashes(selected)
    (selected / "inputs.sha256").write_text(
        "".join(f"{digest}  {path}\n" for path, digest in hashes.items()),
        encoding="utf-8",
        newline="\n",
    )
    return selected


def build_zip(root, destination, *, data=None):
    if data is None:
        data = root / "data"
    if sha256(data / "inputs.sha256") not in (root / "Course.ps1").read_text(encoding="utf-8"):
        raise ValueError("The student launcher expects a different input selection")
    inputs = {"inputs.sha256", *(path.as_posix() for path in OUTLET_FILES)}
    for name, spec in MODELS_TO_COPY.items():
        check_model_files(data / name, spec)
        inputs.update(f"{name}/{filename}" for filename in spec["files"])
    if set(file_hashes(data)) != inputs:
        raise ValueError("Unexpected files in student data")
    for line in (data / "inputs.sha256").read_text(encoding="utf-8").splitlines():
        digest, path = line.split("  ", 1)
        if sha256(data / path) != digest:
            raise ValueError(f"Input checksum differs for {path}")
    members = {name: root / name for name in ROOT_FILES}
    members.update({f"data/{path}": data / path for path in sorted(inputs)})
    destination.parent.mkdir(exist_ok=True, parents=True)
    with ZipFile(destination, "w") as archive:
        for name, source in members.items():
            entry = ZipInfo(f"{NAME}/{name}")
            entry.compress_type = ZIP_DEFLATED
            archive.writestr(entry, source.read_bytes())
    with ZipFile(destination) as archive:
        for name, source in members.items():
            if hashlib.sha256(archive.read(f"{NAME}/{name}")).hexdigest() != sha256(source):
                raise ValueError(f"ZIP verification failed for {name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group()
    source.add_argument(
        "--inputs-from",
        type=Path,
        help="Use the verified data folder from an extracted course ZIP for a launcher update.",
    )
    source.add_argument(
        "--outlet",
        type=Path,
        default=STUDENT / "data" / OUTLET,
        help="Path to the Blue Nob Canyon outlet.shp. Required for the first build.",
    )
    args = parser.parse_args()
    archive = REPO / "dist" / f"{NAME}.zip"
    if args.inputs_from:
        build_zip(STUDENT, archive, data=args.inputs_from)
        print(f"{archive}  {archive.stat().st_size} bytes  SHA-256 {sha256(archive)}")
        return
    if not args.outlet.is_file() or args.outlet.suffix.lower() != ".shp":
        parser.error("Use --outlet with the path to the Blue Nob Canyon outlet.shp")
    work = REPO / "work" / f"lesson00_build_{datetime.now():%Y%m%d_%H%M%S}_{uuid4().hex[:6]}"
    print(f"Copy and verification records in {work}", flush=True)
    selected = prepare(work, args.outlet)
    if sha256(selected / "inputs.sha256") not in (STUDENT / "Course.ps1").read_text(
        encoding="utf-8"
    ):
        raise ValueError("Source files differ from the approved course inputs")
    target = STUDENT / "data"
    if not target.exists():
        shutil.copytree(selected, target)
    if file_hashes(target) != file_hashes(selected):
        raise ValueError(
            "Existing student inputs differ. Inspect the differences before rebuilding."
        )
    build_zip(STUDENT, archive)
    print(f"{archive}  {archive.stat().st_size} bytes  SHA-256 {sha256(archive)}")


if __name__ == "__main__":
    main()
