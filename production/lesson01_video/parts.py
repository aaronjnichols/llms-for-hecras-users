"""Small HTML builders for the Lesson 1 scenes. Timing uses beat numbers, such as "2+.5"."""

from __future__ import annotations

import json
from html import escape

DRAWN = '<div class="tag">Simplified drawing. Your screen may differ.</div>'
PREPARED = '<div class="tag">Prepared example. Your result will differ.</div>'


def heading(text: str) -> str:
    return f"<h2>{text}</h2>"


def rows(items: list[tuple], column: int = 420, top: int = 210) -> str:
    """Return label and detail rows. Each item is (beat, label, detail)."""
    body = "".join(
        f'<div class="row" data-in="{k}"><b>{label}</b><span>{detail}</span></div>'
        for k, label, detail in items
    )
    return f'<div class="rows" style="--c:{column}px;top:{top}px">{body}</div>'


def window(title: str, body: str, x: int, y: int, w: int, h: int, extra: str = "") -> str:
    return (
        f'<div class="win" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px" {extra}>'
        f'<div class="bar">{title}<i>–□×</i></div>'
        f'<div style="height:{h - 55}px;position:relative">{body}</div></div>'
    )


def browser(url: str, images: list[tuple], cam: list, overlay: str = "") -> str:
    """Show page captures of 1440 x 810. Each image is (file, beat in, beat out)."""
    layers = "".join(
        f'<img src="{src}" class="abs" style="left:0;top:0;width:1440px" data-mv="0" '
        f'data-in="{start}"{f" data-out={stop}" if stop else ""}>'
        for src, start, stop in images
    )
    return (
        '<div class="win" style="left:240px;top:124px;width:1440px;height:864px">'
        f'<div class="bar"><div class="url">{url}</div></div>'
        '<div style="position:relative;width:1440px;height:810px;overflow:hidden">'
        f'<div class="abs" style="width:1440px;height:810px" data-cam=\'{json.dumps(cam)}\' '
        f'data-w="1440" data-h="810" data-z="1">{layers}{overlay}</div></div></div>'
    )


def cursor(path: list, scale: float = 1) -> str:
    return f'<div class="cursor" data-s="{scale}" data-path=\'{json.dumps(path)}\'></div>'


def ring(x: int, y: int, w: int, h: int, start: str, stop: str = "") -> str:
    end = f'data-out="{stop}"' if stop else ""
    return (
        f'<div class="ring" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px" '
        f'data-in="{start}" {end}></div>'
    )


def note(text: str, x: int, y: int, start: str, stop: str = "", width: int = 520) -> str:
    end = f'data-out="{stop}"' if stop else ""
    return (
        f'<div class="note" style="left:{x}px;top:{y}px;max-width:{width}px" '
        f'data-in="{start}" {end}>{text}</div>'
    )


def file_rows(items: list[tuple]) -> str:
    """Return File Explorer rows. Each item is (id, icon, name, detail, highlight beats)."""
    return "".join(
        f'<div class="f" id="{i}" {f"data-on={on}" if on else ""}>'
        f'<div class="ic {icon}"></div><div>{name}</div><small>{detail}</small></div>'
        for i, icon, name, detail, on in items
    )


def app(
    messages: str = "",
    composer: str = "",
    *,
    view: str = "Codex",
    project: str = '<div class="it on">HECRAS-Course</div>',
    model: str = "GPT-6.2 Sol · Medium",
    perm: str = "Ask for approval",
    overlay: str = "",
    title: str = "",
    slim: bool = False,
    tall: str = "",
) -> str:
    """Draw a simplified ChatGPT desktop window. A tall message box holds a long prompt."""
    side = (
        f'<div class="side"><div id="view" class="it b" style="font-size:31px">{view} ⌄</div>'
        '<div class="it" id="newchat">New chat</div>'
        f'<div class="hd" id="projhd">Projects</div>{project}'
        '<div class="hd">Recents</div><div class="it mut">Untitled chat</div></div>'
    )
    controls = f'<div class="model">{model} ⌄</div><div class="send">↑</div>'
    main = (
        f'<div class="main{" slim" if slim else ""}"><div class="msgs">{messages}</div>'
        f"{tall.format(controls=controls)}"
        f'<div class="comp" id="comp">{composer}<div class="model" id="model">{model} ⌄</div>'
        '<div class="send" id="send">↑</div></div>'
        f'<div class="perm" id="perm">{perm} ⌄</div></div>'
    )
    body = f'<div style="display:flex;height:100%">{side}{main}</div>{overlay}'
    return heading(title) + DRAWN + window("ChatGPT", body, 150, 130, 1620, 870)


def prompt(text: str, start: str, sent: str, cps: int = 38) -> tuple[str, str]:
    """Return a tall message box that types itself, and the sent message that replaces it."""
    typed = (
        f'<div class="comp tall" data-out="{sent}" data-mv="0">'
        f'<span data-type="{start}" data-cps="{cps}">{escape(text)}</span>{{controls}}</div>'
    )
    return typed, f'<div class="u" data-in="{sent}">{escape(text)}</div>'


def steps(items: list[tuple[str, str]]) -> str:
    return "".join(f'<div class="step" data-in="{k}">{text}</div>' for k, text in items)
