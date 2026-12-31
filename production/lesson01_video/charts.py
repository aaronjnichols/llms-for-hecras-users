"""Charts for the Lesson 1 video, drawn as SVG from recorded values."""

from __future__ import annotations

import math

# Artificial Analysis Intelligence Index v5.1.1 and OpenAI list prices, read 2026-12-31.
# Prices are US dollars per one million tokens, standard tier, up to 272K input tokens.
EFFORTS = ["Low", "Medium", "High", "Extra high", "Max"]
MODELS = {
    "GPT-6.3 Astra": {"in": 8.00, "out": 40.00, "scores": [39, 54, 58, 59, 61], "hue": "#257de0"},
    "GPT-6.2 Sol": {"in": 2.00, "out": 10.00, "scores": [36, 48, 51, 52, 54], "hue": "#e0601c"},
    "GPT-6.1 Terra": {"in": 1.00, "out": 5.00, "scores": [25, 34, 38, 41, 47], "hue": "#00957a"},
    "GPT-6 Luna": {"in": 0.10, "out": 0.50, "scores": [9, 16, 19, 21, 24], "hue": "#6a4ce2"},
}


def model_table() -> str:
    """Rows of score bars and price bars. Each panel has its own zero-based scale."""
    out = [
        '<svg class="abs" style="left:110px;top:200px" width="1700" height="640">',
        '<g font-size="27" fill="#566772"><text x="330" y="30">Intelligence Index score</text>',
        '<g data-in="6"><text x="900" y="30">Input price</text>',
        '<text x="1130" y="30">Output price</text></g></g>',
    ]
    for i, (name, m) in enumerate(MODELS.items()):
        y, beat, score = 60 + i * 140, 2 + i, m["scores"][-1]
        width, price = score / 65 * 440, m["out"] / 40 * 400
        out.append(
            f'<g data-in="{beat}"><text x="0" y="{y + 52}" font-size="36" font-weight="650" '
            f'fill="#14232e">{name}</text><rect x="330" y="{y + 12}" width="{width:.0f}" '
            f'height="56" rx="4" fill="#1769aa"/><text x="{330 + width + 14:.0f}" y="{y + 53}" '
            f'font-size="38" font-weight="650" fill="#14232e">{score}</text></g>'
            f'<g data-in="{6 + i * 0.0:.0f}+{1.2 + i * 0.9:.1f}"><text x="900" y="{y + 53}" '
            f'font-size="36" fill="#14232e">${m["in"]:.2f}</text>'
            f'<rect x="1130" y="{y + 12}" width="{max(price, 3):.0f}" height="56" rx="4" '
            f'fill="#1769aa"/><text x="{1130 + price + 14:.0f}" y="{y + 53}" font-size="36" '
            f'font-weight="650" fill="#14232e">${m["out"]:.2f}</text></g>'
            f'<line x1="0" x2="1700" y1="{y + 104}" y2="{y + 104}" stroke="#d5dddf" '
            'stroke-width="2"/>'
        )
    return "".join(out) + "</svg>"


def effort_lines() -> str:
    """Score by reasoning effort, with each line named at its end."""
    left, top, width, height = 90, 20, 1180, 660

    def px(i: int) -> float:
        return left + i * width / 4

    def py(v: float) -> float:
        return top + height * (1 - v / 70)

    out = ['<svg class="abs" style="left:110px;top:190px" width="1700" height="780">']
    for v in range(0, 71, 10):
        out.append(
            f'<line x1="{left}" x2="{left + width}" y1="{py(v)}" y2="{py(v)}" stroke="#d5dddf" '
            f'stroke-width="2"/><text x="{left - 18}" y="{py(v) + 9}" text-anchor="end" '
            f'font-size="25" fill="#566772">{v}</text>'
        )
    for i, name in enumerate(EFFORTS):
        out.append(
            f'<text x="{px(i)}" y="{top + height + 46}" text-anchor="middle" font-size="27" '
            f'fill="#566772">{name}</text>'
        )
    for n, (name, m) in enumerate(MODELS.items()):
        points = [(px(i), py(v)) for i, v in enumerate(m["scores"])]
        path = "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in points)
        start = f"1+{n * 0.7:.1f}"
        out.append(
            f'<path d="{path}" fill="none" stroke="{m["hue"]}" stroke-width="5" '
            f'data-draw="{start}"/><g data-in="{start}">'
        )
        out.extend(
            f'<circle cx="{x:.0f}" cy="{y:.0f}" r="9" fill="{m["hue"]}" stroke="#f5f7f6" '
            'stroke-width="3"/>'
            for x, y in points
        )
        x, y = points[-1]
        out.append(
            f'<text x="{x + 38:.0f}" y="{y + 11:.0f}" font-size="32" font-weight="650" '
            f'fill="#14232e">{name}, {m["scores"][-1]}</text></g>'
        )
    # Two callouts: Astra at medium equals Sol at max. Sol at high beats Terra at max.
    for beat, i, v, stop in (
        ("2", 1, 54, "3"),
        ("2", 4, 54, "3"),
        ("3", 2, 51, "4"),
        ("3", 4, 47, "4"),
    ):
        out.append(
            f'<circle data-in="{beat}" data-out="{stop}" data-mv="0" cx="{px(i)}" cy="{py(v)}" '
            'r="24" fill="none" stroke="#14232e" stroke-width="5"/>'
        )
    return "".join(out) + "</svg>"


def flood_bars(series: list) -> str:
    """Annual peak flow by water year. The largest year is highlighted."""
    left, top, width, height = 110, 30, 1540, 560
    first, last = series[0][0], series[-1][0]
    step = width / (last - first + 1)
    out = ['<svg class="abs" style="left:110px;top:180px" width="1700" height="700">']
    for v in range(0, 125_000, 40_000):
        y = top + height * (1 - v / 125_000)
        out.append(
            f'<line x1="{left}" x2="{left + width}" y1="{y:.0f}" y2="{y:.0f}" stroke="#d5dddf" '
            f'stroke-width="2"/><text x="{left - 14}" y="{y + 9:.0f}" text-anchor="end" '
            f'font-size="25" fill="#566772">{v:,}</text>'
        )
    for year, flow in series:
        h = flow / 125_000 * height
        x = left + (year - first) * step
        fill = "#e0601c" if year == 2016 else "#1769aa"
        beat = "2" if year == 2016 else f"1+{(year - first) * 0.02:.2f}"
        out.append(
            f'<rect data-in="{beat}" x="{x:.1f}" y="{top + height - h:.1f}" '
            f'width="{step - 3:.1f}" height="{h:.1f}" rx="3" fill="{fill}"/>'
        )
        if year % 10 == 0:
            out.append(
                f'<text x="{x + step / 2:.0f}" y="{top + height + 40}" text-anchor="middle" '
                f'font-size="25" fill="#566772">{year}</text>'
            )
    x16, x74 = (left + (y - first + 0.5) * step for y in (2016, 1974))
    out.append(
        f'<text data-in="2+.5" x="{x16 - 24:.0f}" y="78" text-anchor="end" font-size="31" '
        'font-weight="650" fill="#14232e">August 13, 2016: 120,000 cfs</text>'
        f'<g data-in="3"><line x1="{x74:.0f}" x2="{x74:.0f}" y1="284" y2="404" stroke="#14232e" '
        f'stroke-width="3"/><text x="{x74 - 14:.0f}" y="308" text-anchor="end" font-size="31" '
        'font-weight="650" fill="#14232e">May 23, 1974: 39,500 cfs</text></g>'
    )
    return "".join(out) + "</svg>"


def cross_section(xs: dict, mark_ft: float, beats: tuple[str, str], shade: str = "") -> str:
    """Ground line at one river station with the observed water level in the flow file.

    The two beats show the ground and the water level. A shade beat adds the revised version.
    """
    show, level = beats
    left, top, width, height = 90, 14, 960, 290
    pts = xs["pts"]
    x_max = max(p[0] for p in pts)

    def px(v: float) -> float:
        return left + v / x_max * width

    def py(v: float) -> float:
        return top + height * (1 - (v - 200) / 24)

    ground = "M" + "L".join(f"{px(x):.1f} {py(z):.1f}" for x, z in pts)
    out = [f'<svg width="1090" height="385" data-in="{show}">']
    for v in range(200, 225, 8):
        out.append(
            f'<line x1="{left}" x2="{left + width}" y1="{py(v):.0f}" y2="{py(v):.0f}" '
            f'stroke="#d5dddf" stroke-width="2"/><text x="{left - 12}" y="{py(v) + 8:.0f}" '
            f'text-anchor="end" font-size="23" fill="#566772">{v}</text>'
        )
    for v in range(0, math.floor(x_max) + 1, 600):
        out.append(
            f'<text x="{px(v):.0f}" y="{top + height + 34}" text-anchor="middle" '
            f'font-size="23" fill="#566772">{v}</text>'
        )
    if shade:
        water, bed = (
            py(mark_ft),
            "L".join(f"{px(x):.1f} {max(py(z), py(mark_ft)):.1f}" for x, z in pts),
        )
        out.append(
            f'<path data-in="{shade}" data-mv="0" fill="#bfdcf0" '
            f'd="M{px(pts[0][0])} {water:.1f}L{bed}L{px(x_max)} {water:.1f}Z"/>'
        )
        for name, x, anchor, dx in (
            ("Left bank", xs["lb"], "end", -14),
            ("Right bank", xs["rb"], "start", 14),
        ):
            z = min(pts, key=lambda p: abs(p[0] - x))[1]
            out.append(
                f'<g data-in="{shade}+.8" data-mv="0"><circle cx="{px(x):.0f}" cy="{py(z):.0f}" r="9" '
                f'fill="#e0601c" stroke="#fff" stroke-width="3"/><text x="{px(x) + dx:.0f}" '
                f'y="{py(201):.0f}" text-anchor="{anchor}" font-size="24" fill="#14232e">{name}, '
                f"{x:.0f} ft</text></g>"
            )
    out.append(
        f'<path d="{ground}" fill="none" stroke="#5b4a36" stroke-width="5" data-draw="{show}+.2"/>'
        f'<g data-in="{level}"><line x1="{left}" x2="{left + width}" y1="{py(mark_ft):.0f}" '
        f'y2="{py(mark_ft):.0f}" stroke="#1769aa" stroke-width="4" stroke-dasharray="14 9"/>'
        f'<text x="{left + width - 8}" y="{py(mark_ft) - 14:.0f}" text-anchor="end" '
        f'font-size="25" font-weight="650" fill="#14232e">Observed, May 1974: {mark_ft} ft</text>'
        f'</g><text x="{left + width / 2}" y="{top + height + 66}" text-anchor="middle" '
        'font-size="23" fill="#566772">Station, ft (vertical axis: elevation, ft)</text></svg>'
    )
    return "".join(out)
