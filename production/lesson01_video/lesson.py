"""Lesson 1 narration and scenes. Edit the text here, then run build.py."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path

from charts import cross_section, effort_lines, flood_bars, model_table
from parts import (
    DRAWN,
    PREPARED,
    app,
    browser,
    cursor,
    file_rows,
    heading,
    note,
    prompt,
    ring,
    rows,
    steps,
    window,
)


@dataclass
class Scene:
    id: str
    chapter: str
    say: list[str]
    html: str
    cls: str = ""


COURSE = "github.com/aaronjnichols/llms-for-hecras-users"
HEC = "hec.usace.army.mil/software/hec-ras/download.aspx"
BEAVER = "data/Example_Projects_7_0/Applications Guide/Example 2 - Beaver Creek"
CLIP = '<img class="abs" style="left:0;top:0" data-frames="{}" data-n="1500" data-map=\'{}\'>'


def clip(path: str, keys: list) -> str:
    return CLIP.format(path, json.dumps(keys))


def lower_third(text: str, start: str, stop: str = "") -> str:
    end = f'data-out="{stop}"' if stop else ""
    return (
        '<div class="abs" style="left:110px;bottom:96px;background:rgba(12,26,35,.86);'
        'color:#eef3f4;font-size:34px;padding:16px 26px;border-radius:10px;max-width:1250px" '
        f'data-in="{start}" {end}>{text}</div>'
    )


def scenes(assets: Path) -> list[Scene]:
    frames = (assets / "clip").as_uri()
    img = {n: (assets / f"{n}.png").as_uri() for n in ("repo", "repo_code", "hec")}
    img |= {n: (assets / f"{n}.png").as_uri() for n in ("hec_archive_closed", "hec_archive")}
    bridge = (assets / "bridge.jpg").as_uri()
    flood = json.loads((assets / "flood.json").read_text())
    xs = json.loads((assets / "xs541.json").read_text())
    backdrop = (
        f'<img class="abs" style="left:0;top:0;opacity:.75" src="{frames}/0480.jpg"><div class="abs" '
        'style="inset:0;background:linear-gradient(90deg,#0c1a23 32%,rgba(12,26,35,.15))"></div>'
    )
    out: list[Scene] = []

    def add(id_: str, chapter: str, say: list[str], html: str, cls: str = "") -> None:
        out.append(Scene(id_, chapter, say, html, cls))

    # ---------------------------------------------------------------- opening
    ch = "Welcome"
    add(
        "open",
        ch,
        [
            "This is the storm drain system under part of Davis, California. "
            "It has 132 pipes, and every one of them came out of a HEC-RAS model.",
            "Nobody drew this by hand. An AI agent read the geometry file, lined it up with the "
            "terrain, and wrote the program you are looking at.",
            "Then it checked every pipe, and found eight that slope uphill.",
            "In this course, you will learn to direct that kind of work on your own HEC-RAS "
            "models, using ChatGPT. And you do not need to be a programmer to do it.",
        ],
        clip(frames, [["0", 0], ["1", 0.3], ["2", 0.58], ["3", 0.85], ["3+9", 1]])
        + lower_third("Davis storm system, from the HEC-RAS example projects", "0+1", "2"),
        "dark",
    )
    add(
        "title",
        ch,
        [
            "Welcome to LLMs for HEC-RAS Users. LLM stands for large language model. "
            "That is the kind of AI behind ChatGPT.",
            "This is lesson one. We will get your computer set up, take a first look at ChatGPT, "
            "and see what it can do with real engineering files.",
        ],
        backdrop
        + '<div class="abs" style="left:110px;top:340px" data-in="0"><h1>LLMs for<br>HEC-RAS Users'
        '</h1></div><div class="abs mut" style="left:116px;top:640px;font-size:46px" data-in="1">'
        "Lesson 1: Set up your computer and meet ChatGPT</div>",
        "dark",
    )
    add(
        "agenda",
        ch,
        [
            "Here is the plan for this lesson.",
            "First, what you need: a Windows computer, HEC-RAS, and a ChatGPT subscription.",
            "Second, we download the course folder from GitHub, run the setup, and look at what "
            "is inside.",
            "Third, we install the ChatGPT desktop app, learn where things are, and connect it to "
            "the course folder.",
            "Fourth, we give it some work. We start with something simple, and finish with two "
            "examples that show why this is worth your time.",
            "And last, we compare the models you can choose from, how capable they are, and what "
            "they cost.",
            "You can follow along and pause as you go, or watch it through once and then come "
            "back to do the steps.",
        ],
        heading("What we will cover")
        + rows(
            [
                (1, "What you need", "Windows, HEC-RAS 7.0.1, ChatGPT Plus"),
                (2, "The course folder", "Download it, run setup, look inside"),
                (3, "ChatGPT", "Install the desktop app and connect the folder"),
                (4, "Examples", "From one simple question to two larger jobs"),
                (5, "Models", "Capability, reasoning effort, and cost"),
            ]
        ),
    )

    # ---------------------------------------------------------- what you need
    ch = "What you need"
    add(
        "need",
        ch,
        [
            "Let us start with what you need.",
            "You need a 64-bit Windows computer. HEC-RAS is a Windows program, so the whole "
            "course is built around Windows.",
            "You need HEC-RAS version 7.0.1. The exact version matters, and we will come back to "
            "that in a moment.",
            "You need a paid ChatGPT plan. The Plus plan is twenty dollars a month, and that is "
            "the minimum we recommend for following along. If you already have a higher plan, or "
            "one through your company, that can work too.",
            "And you need an internet connection, and permission to install software. If this is "
            "a work computer, check with your IT group before you start.",
            "You do not need to install Python yourself. You do not need Git. And you do not need "
            "any coding experience. The setup takes care of the technical pieces.",
        ],
        heading("What you need")
        + rows(
            [
                (1, "Windows, 64-bit", "HEC-RAS is a Windows program"),
                (2, "HEC-RAS 7.0.1", "This exact version. It is free from HEC"),
                (3, "ChatGPT Plus", "$20 per month, or a higher plan"),
                (4, "Permission to install", "On a work computer, ask your IT group first"),
                (5, "Not needed", "Python, Git, or coding experience"),
            ],
            column=520,
        ),
    )
    add(
        "hec",
        "Install HEC-RAS 7.0.1",
        [
            "Here is the download page on the HEC website. At the time of this recording, the big "
            "download at the top is version 7.0.2. That is not the one we want.",
            "The course models were run and checked in 7.0.1, and the course tool looks for that "
            "version. If it finds a different one, it stops.",
            "So scroll down, past the example projects, to the box called HEC-RAS Archived "
            "Versions. The list is closed at first. Click Archived Versions to open it.",
            "The first item is the HEC-RAS 7.0.1 Setup Package. Download that one, and run the "
            "installer.",
            "If you already have other versions of HEC-RAS, you can leave them alone. Each "
            "version installs in its own folder.",
            "When the installation finishes, open HEC-RAS 7.0.1 once. Accept the terms, get "
            "through any first time messages, and close it. Now it is ready for the course.",
        ],
        heading("Get HEC-RAS 7.0.1, not the newest version")
        + browser(
            HEC,
            [
                (img["hec"], "0", "2+1"),
                (img["hec_archive_closed"], "2+1", "2+7"),
                (img["hec_archive"], "2+7", ""),
            ],
            [
                ["0", 720, 405, 1],
                ["0+3", 800, 300, 1.35],
                ["2", 720, 405, 1],
                ["2+3", 720, 400, 1.25],
                ["3", 760, 430, 1.5],
                ["4", 720, 405, 1.1],
            ],
            ring(440, 226, 220, 46, "0+4", "2")
            + ring(476, 397, 324, 30, "3+.5")
            + cursor([["2+2.5", 900, 600], ["2+6.6", 520, 390, 1], ["3+3", 520, 414, 1]], 0.7),
        ),
        "shot",
    )

    # ------------------------------------------------------ download the folder
    ch = "Download the course folder"
    add(
        "github",
        ch,
        [
            "Next, the course folder. It lives on GitHub. GitHub is a website where people share "
            "code and keep track of changes to it. For this course, think of it as a download "
            "page.",
            "The address is on the screen, and there is a link next to this video. You do not "
            "need a GitHub account.",
            "Find the green button that says Code, and click it.",
            "At the bottom of that little menu, choose Download ZIP. Your browser saves the file, "
            "usually in your Downloads folder.",
            "If you already use Git, you can clone the repository instead. If that sentence means "
            "nothing to you, that is fine. Download the ZIP.",
        ],
        heading("Download the course folder from GitHub")
        + browser(
            COURSE,
            [(img["repo"], "0", "2+3"), (img["repo_code"], "2+3", "")],
            [["0", 720, 405, 1], ["2", 850, 380, 1.5], ["4", 720, 405, 1.1]],
            ring(626, 505, 384, 32, "3+.5", "4")
            + cursor([["2", 700, 600], ["2+2.7", 962, 277, 1], ["3+2.5", 700, 520, 1]], 0.65),
        ),
        "shot",
    )
    extract_before = file_rows(
        [
            ("zip", "", "llms-for-hecras-users-main.zip", "Compressed folder", "0..9"),
            ("o1", "d", "site-photos.pdf", "PDF document", ""),
            ("o2", "d", "invoice-0412.pdf", "PDF document", ""),
        ]
    )
    add(
        "extract",
        ch,
        [
            "Now open your Downloads folder. A ZIP file is a package, and you need to unpack it "
            "before anything inside will run properly.",
            "Right-click the ZIP file, and choose Extract All.",
            "Windows asks where to put the files. Use a short location near the top of your C "
            "drive. In this lesson, we use C, HECRAS-Course.",
            "There are two rules for this location. First, keep the path short. The setup accepts "
            "80 characters or fewer, because some of the Python files have long names, and "
            "Windows has limits.",
            "Second, keep it out of OneDrive. OneDrive tries to sync files while programs are "
            "still writing them, and that causes problems. On many computers, the Desktop and "
            "Documents folders are inside OneDrive, so avoid those too.",
            "When it finishes, open the folder. You may see another folder with the same name "
            "inside it. Keep going until you see two files, called Setup Course and Run Models. "
            "That is the course folder.",
        ],
        heading("Extract it to a short path, outside OneDrive")
        + DRAWN
        + window("Downloads", extract_before, 110, 170, 860, 420)
        + '<div class="menu" style="left:420px;top:300px;width:330px" data-in="1+1.5" '
        'data-out="2"><div>Open</div><div id="ext" data-on="1+2.6">Extract All…</div>'
        "<div>Copy as path</div></div>"
        + window(
            "Extract Compressed (Zipped) Folders",
            '<div style="padding:34px"><div>Files will be extracted to this folder:</div>'
            '<div style="border:2px solid #b9c5ca;border-radius:8px;padding:12px 18px;'
            'margin-top:18px" class="mono"><span data-type="2+3" data-cps="14">'
            "C:\\HECRAS-Course</span></div></div>",
            1010,
            170,
            800,
            300,
            'data-in="2"',
        )
        + '<div class="abs" style="left:1010px;top:510px;width:800px;font-size:32px">'
        '<div data-in="3" style="margin-bottom:22px"><b class="b">Short path.</b> 80 characters '
        'or fewer.</div><div data-in="4"><b class="b">Not in OneDrive.</b> Check Desktop and '
        "Documents, because they are often inside it.</div></div>"
        + window(
            "C:\\HECRAS-Course",
            file_rows(
                [
                    ("d1", "", "docs", "File folder", ""),
                    ("d2", "", "scripts", "File folder", ""),
                    ("c1", "g", "Run Models.cmd", "Windows Command Script", "5+6"),
                    ("c2", "g", "Setup Course.cmd", "Windows Command Script", "5+6"),
                ]
            ),
            110,
            640,
            860,
            330,
            'data-in="5"',
        )
        + cursor(
            [["0+4", 700, 520], ["1", "#zip"], ["1+1.4", "#zip", 0.4, 1], ["1+3", "#ext", 0.5, 1]]
        ),
        "app",
    )

    # ------------------------------------------------------------------ setup
    ch = "Run the setup"
    term = '<div class="term mono">{}</div>'

    def line(k: str, text: str, cls: str = "") -> str:
        return f'<div data-in="{k}" data-mv="0" class="{cls}">{text}</div>'

    add(
        "setup",
        ch,
        [
            "Double-click Setup Course. A black window opens with white text. That is normal. "
            "Leave it open and let it work.",
            "Windows may show a warning, because this is a script that came from the internet. "
            "Check that the file is the one from the course folder, and then choose to run it.",
            "Here is what the setup does. First, it looks for Python 3.13 on your computer. "
            "Python is the programming language that ChatGPT will use to build tools for you. If "
            "you do not have the right version, setup downloads it from the official Python site "
            "and installs it for your user account.",
            "Next, it creates a private Python environment inside the course folder, and installs "
            "a fixed set of libraries for reading HEC-RAS files, working with maps, and making "
            "plots. Everyone in the course gets the same versions, so what works in the lesson "
            "should work for you.",
            "Then it downloads two HEC-RAS example models, called Beaver Creek and Davis, and "
            "checks that the files arrived intact.",
            "On our test computer, this took about four minutes. Yours may take longer, "
            "depending on your internet connection.",
            "Wait until you see this line: SETUP COMPLETE. Next, open Run Models. If you see "
            "SETUP FAILED instead, read the message above it. It tells you what went wrong and "
            "where the log file is. The most common causes are a long path and a OneDrive folder.",
        ],
        heading("Step 1: Setup Course.cmd")
        + '<div class="tag">Messages from the course script. Paths shortened.</div>'
        + window(
            "Setup Course.cmd",
            term.format(
                line("0+2", "Setup log: C:\\HECRAS-Course\\outputs\\setup_…\\setup.log")
                + line("2+1", "Check Python 3.13.")
                + line("2+9", "Download Python 3.13.15 from python.org.")
                + line("2+13", "Use Python: C:\\Users\\you\\AppData\\Local\\Programs\\Python\\…")
                + line("3+1", "Install the pinned course packages.")
                + line("4", "Prepare the course model inputs.")
                + line("4+3", "Sources prepared. Receipt: C:\\HECRAS-Course\\outputs\\…")
                + line("6", "SETUP COMPLETE. Next, open Run Models.cmd.", "ok")
            ),
            110,
            180,
            1700,
            560,
        )
        + '<div class="abs" style="left:110px;top:780px;width:1700px;display:grid;'
        'grid-template-columns:repeat(3,1fr);gap:40px;font-size:30px">'
        '<div data-in="2"><b class="b">Python 3.13</b><br><span class="mut">Found, or installed '
        'for you</span></div><div data-in="3"><b class="b">Course libraries</b><br>'
        '<span class="mut">HEC-RAS files, maps, plots</span></div><div data-in="4">'
        '<b class="b">Two models</b><br><span class="mut">Beaver Creek and Davis</span></div>'
        "</div>",
    )
    add(
        "run",
        ch,
        [
            "Now double-click Run Models. This is the real test. It uses your copy of HEC-RAS to "
            "run both models, and then it checks the results.",
            "It does not touch the original model files. It makes a complete copy of each model, "
            "and runs the copy. We will follow that rule for the whole course.",
            "Beaver Creek is a small steady flow model with one bridge. It takes a few seconds.",
            "Davis is the storm drain system you saw at the start. It is an unsteady model with a "
            "pipe network, so it takes a few minutes. On our test computer, both models together "
            "took about five minutes.",
            "When it is done, it prints the location of a file called FIRST_RUN_RESULTS. Open it, "
            "and look for the word PASS.",
            "The file also lists where the working copies are. Open those projects in HEC-RAS "
            "and look at the results yourself. Check a profile plot for Beaver Creek, and a "
            "hydrograph for Davis.",
            "And please notice the last line in that file. These checks do not establish "
            "engineering validity. A program that runs without errors is not the same as a model "
            "that is right. You are still the engineer.",
        ],
        heading("Step 2: Run Models.cmd")
        + '<div class="tag">Messages from the course script. Paths shortened.</div>'
        + window(
            "Run Models.cmd",
            term.format(
                line("0+2", "Run summary: C:\\HECRAS-Course\\outputs\\lesson00_…")
                + line("2", "Run beaver-creek, plan 01.")
                + line("3", "Run davis, plan 02.")
                + line("4", "Models complete. Read …\\FIRST_RUN_RESULTS.txt", "ok")
            ),
            110,
            180,
            1700,
            330,
        )
        + window(
            "FIRST_RUN_RESULTS.txt",
            '<div class="mono" style="padding:24px 32px;font-size:26px;line-height:1.5">'
            'Course model results<br><b data-on="4+4" id="pass">PASS</b><br><br>'
            "Model: beaver-creek, plan 01<br>Lesson checks passed: True<br>"
            "Work project: C:\\HECRAS-Course\\work\\…\\BEAVCREK.prj<br>…<br><br>"
            '<span data-in="6" data-mv="0" class="b">These checks do not establish engineering '
            "validity.</span></div>",
            110,
            545,
            1700,
            440,
            'data-in="4+2"',
        ),
    )

    # ------------------------------------------------------------ folder tour
    ch = "What is in the folder"
    tour = [
        ("t1", "", "data", "Original models. Read only", "1..2"),
        ("t2", "", "work", "Disposable model copies", "2..3"),
        ("t3", "", "outputs", "Results, plots, logs", "3..4"),
        ("t4", "", "scripts", "Course Python tools", "4..5"),
        ("t5", "", "docs", "Written instructions", "4..5"),
        ("t6", "", "tests", "Checks on the tools", "4..5"),
        ("t7", "", ".venv", "Private Python environment", "5..6"),
        ("t8", "d", "AGENTS.md", "Rules for the AI agent", "6..9"),
        ("t9", "d", "README.md", "Start here", ""),
        ("t10", "g", "Run Models.cmd", "Runs both models", ""),
        ("t11", "g", "Setup Course.cmd", "Sets up everything", ""),
    ]
    add(
        "tour",
        ch,
        [
            "While you have the folder open, let us look at what is inside. You do not need to "
            "memorize this, but three of these folders matter in every lesson.",
            "The first is data. It holds the original HEC-RAS models. Treat it as read only. We "
            "never edit it, and we never run a model in there.",
            "The second is work. When we want to change or run a model, we copy it here first. "
            "If something goes wrong, delete the copy and start again.",
            "The third is outputs. Tables, plots, reports, and log files go here.",
            "So remember it this way. Data is the original, work is the copy, and outputs are the "
            "results. The other folders support those. Scripts holds the Python tools for the "
            "lessons, docs holds the written instructions, and tests holds checks for the tools.",
            "The folder called dot venv is the private Python environment that setup created. "
            "Leave it alone.",
            "And then there is a file called AGENTS dot M D. This one is worth opening.",
        ],
        heading("Three folders to remember: data, work, outputs")
        + window("C:\\HECRAS-Course", file_rows(tour), 110, 180, 1060, 700)
        + '<div class="abs" style="left:1230px;top:190px;width:580px;font-size:34px">'
        '<div data-in="1" style="margin-bottom:36px"><b class="b">data</b><br>'
        '<span class="mut">The original. Do not change it.</span></div>'
        '<div data-in="2" style="margin-bottom:36px"><b class="b">work</b><br>'
        '<span class="mut">The copy. Change it freely.</span></div>'
        '<div data-in="3"><b class="b">outputs</b><br><span class="mut">The results you keep.'
        "</span></div></div>",
    )
    rules = [
        ("1", "Treat everything under <code>data/</code> as immutable source material."),
        ("2", "Make units and CRS explicit before calculating distance, area, or volume."),
        ("3", "Fail with actionable messages. Do not use … fabricated values."),
        ("4", "Report what was checked, what was not checked, and where the evidence came from."),
    ]
    add(
        "agents",
        ch,
        [
            "AGENTS dot M D is a plain text file. It holds written instructions for the AI. When "
            "you work in this folder with Codex, which is part of the ChatGPT app, it reads this "
            "file before it starts.",
            "It says, for example, that everything in the data folder is source material, and "
            "must not be changed.",
            "It says to be clear about units and coordinate systems before calculating anything.",
            "It says to stop with a useful message when something fails, and never to make up "
            "values.",
            "And it says to report what was checked, and what was not.",
            "Think of it as the instructions you would give a new engineer on their first day. "
            "Later in the course, you will write your own for your own projects.",
            "One caution. These are instructions, not a lock on the door. An AI can still make a "
            "mistake, so keep a backup of any model you care about.",
        ],
        heading("AGENTS.md: standing instructions for the AI")
        + window(
            "AGENTS.md (selected lines)",
            '<div style="padding:26px 40px;font-size:33px">'
            + "".join(f'<div style="padding:20px 0" data-in="{k}">• {t}</div>' for k, t in rules)
            + "</div>",
            110,
            190,
            1700,
            500,
        )
        + '<div class="abs" style="left:110px;top:740px;font-size:34px;width:1600px" data-in="6">'
        '<b class="b">Instructions, not a lock.</b> <span class="mut">Keep a backup of any model '
        "you care about.</span></div>",
    )

    # ---------------------------------------------------------- chatgpt basics
    ch = "Get the ChatGPT desktop app"
    add(
        "plan",
        ch,
        [
            "Now for ChatGPT. You may have used it already in a web browser. For this course, we "
            "use the desktop app, and there is a good reason for that.",
            "In the browser, ChatGPT works with what you type and what you upload. If you upload "
            "a file, it gets a copy.",
            "The desktop app can work directly with the folders on your computer, if you allow "
            "it. It can open your files, create new ones, and run programs.",
            "For HEC-RAS work, that is a big difference. A model is not one file. It is a project "
            "file, geometry, flow, plans, terrain, and results, and they all refer to each other. "
            "You do not want to upload all of that one piece at a time.",
        ],
        heading("Why the desktop app?")
        + '<div class="abs" style="left:110px;top:220px;width:800px" data-in="1">'
        '<b class="b" style="font-size:44px">In the browser</b><p class="mut" '
        'style="font-size:36px">You upload a copy of a file.<br>ChatGPT works on that copy.</p>'
        '</div><div class="abs" style="left:1010px;top:220px;width:800px" data-in="2">'
        '<b class="b" style="font-size:44px">In the desktop app</b><p class="mut" '
        'style="font-size:36px">ChatGPT opens a folder you choose.<br>It can read, create, and '
        "run files there.</p></div>"
        + window(
            "A HEC-RAS project is many files",
            '<div style="column-count:2">'
            + file_rows(
                [
                    ("p1", "d", "DavisStormSystem.prj", "Project", ""),
                    ("p2", "d", "DavisStormSystem.g02", "Geometry", ""),
                    ("p3", "d", "DavisStormSystem.g02.hdf", "Geometry, HDF", ""),
                    ("p4", "d", "DavisStormSystem.p02", "Plan", ""),
                    ("p5", "d", "DavisStormSystem.u01", "Unsteady flow", ""),
                    ("p6", "d", "DavisStormSystem.rasmap", "RAS Mapper", ""),
                    ("p7", "", "Terrain", "Folder", ""),
                    ("p8", "", "GIS", "Folder", ""),
                ]
            )
            + "</div>",
            110,
            530,
            1700,
            340,
            'data-in="3"',
        ),
    )
    add(
        "install",
        ch,
        [
            "First, the plan. Go to chatgpt dot com, sign in or create an account, and upgrade to "
            "Plus. That is twenty dollars a month.",
            "The free plan includes only limited access to these tools, and you would likely run "
            "out in the middle of a lesson.",
            "Plus includes the more capable models, and more room to use them. There is still a "
            "usage limit that resets over time. If you reach it, you wait for the reset. You can "
            "check it in the app, under Settings, and then Usage.",
            "Next, the app. Go to chatgpt dot com slash download, and choose the Windows version. "
            "It installs through the Microsoft Store.",
            "Open the app, and sign in with the same account you used for your subscription.",
        ],
        heading("Get the plan, then the app")
        + rows(
            [
                (0, "1. Subscribe", "chatgpt.com, then choose Plus ($20 per month)"),
                (3, "2. Download", "chatgpt.com/download, then choose Windows"),
                (4, "3. Sign in", "Use the same account as your subscription"),
            ]
        )
        + '<div class="abs" style="left:110px;top:640px;width:1500px;font-size:34px" data-in="2">'
        '<b class="b">Plus has a usage limit.</b><br><span class="mut">Check what is left in '
        "Settings, then Usage. Plan details can change, so check the pricing page.</span></div>",
    )

    ch = "A tour of the app"
    view_menu = (
        '<div class="menu" style="left:22px;top:84px;width:430px" data-in="4" data-out="7+3">'
        '<div data-on="5..6">ChatGPT<small>Create, learn, and explore</small></div>'
        '<div data-on="6..9">Codex<small>Build, debug, and ship</small></div></div>'
    )
    add(
        "app_tour",
        ch,
        [
            "This is a simplified drawing of the app. The real one has more buttons, and the "
            "layout changes from time to time, but the main parts are the same.",
            "The most important part is this box at the bottom. This is where you type. What you "
            "type is called a prompt. Press Enter, or click the arrow, to send it.",
            "The answers appear above it, in the middle of the window. You can reply, ask for a "
            "change, or ask a follow-up question, and it remembers what was said earlier in that "
            "chat.",
            "On the left is your list of projects and past chats. New Chat starts a fresh one. "
            "It is a good habit to start a new chat for each new task, so old details do not "
            "confuse the new work.",
            "At the top left is a menu that switches between two views.",
            "The ChatGPT view is for everyday questions, writing, and research.",
            "The Codex view is made for working in a folder on your computer. The name suggests "
            "it is only for programmers. Do not let that put you off. It is the same app and the "
            "same account, and you still type in plain English.",
            "For most of this course, we will work in the Codex view, because we are working with "
            "files.",
        ],
        app(
            messages='<div data-in="2"><div class="u">What does Manning\'s n represent?</div>'
            "<div>Manning's n describes how much a channel or surface resists flow. A higher "
            "value means a rougher surface, slower flow, and a deeper water surface for the same "
            "discharge.</div></div>",
            composer='<div class="ph">Ask for anything</div>',
            project='<div class="it">HECRAS-Course</div>',
            title="The main parts of the app",
            overlay=view_menu
            + ring(400, 617, 1180, 146, "1", "2")
            + ring(400, 14, 1172, 480, "2", "3")
            + ring(10, 74, 332, 320, "3", "4")
            + ring(10, 16, 332, 62, "4", "5")
            + note("Type your prompt here", 760, 500, "1", "2")
            + note("Answers appear here", 880, 330, "2", "3")
            + note("Projects and past chats", 370, 200, "3", "4"),
        )
        + cursor(
            [
                ["1+6", "#comp"],
                ["1+9", "#send", 0.5, 1],
                ["3+4", "#newchat", 0.4],
                ["4", "#view", 0.4, 1],
            ]
        ),
        "app",
    )

    ch = "Connect the course folder"
    add(
        "project",
        ch,
        [
            "Now let us connect the app to the course folder. The app calls this a project. A "
            "local project gives ChatGPT access to a folder on your computer, and keeps the chats "
            "about it together.",
            "Make sure you are in the Codex view. Then add a new project. In the Windows app, you "
            "can also press Control and O.",
            "Windows asks you to pick a folder. Go to the C drive, choose HECRAS-Course, and "
            "select it. Pick the folder that has Setup Course and AGENTS dot M D directly inside "
            "it, not the folder above it.",
            "The project now appears on the left. When you start a chat inside this project, "
            "ChatGPT starts in that folder, and it picks up the instructions in AGENTS dot M D.",
            "If you ever need to change the folder, open the menu on the project, and choose Edit "
            "Project.",
            "One thing can be confusing. On the ChatGPT website, there is also something called a "
            "project. That kind keeps chats and uploaded files together, but it does not reach "
            "into the folders on your computer. For this course, you want a local project, in "
            "the desktop app.",
        ],
        app(
            project='<div class="it" id="addp" data-on="1..2">+ Add new project</div>'
            '<div class="it on" id="pr" data-in="3">HECRAS-Course</div>',
            composer='<div class="ph">Ask for anything</div>',
            title="Add the course folder as a local project",
            messages='<div data-in="3+1" style="font-size:31px"><b class="b">HECRAS-Course</b>'
            '<br><span class="mut mono" style="font-size:26px">C:\\HECRAS-Course</span></div>',
        )
        + window(
            "Select folder",
            file_rows(
                [
                    ("w1", "", "HEC", "File folder", ""),
                    ("w2", "", "HECRAS-Course", "File folder", "2+4"),
                    ("w3", "", "Projects", "File folder", ""),
                    ("w4", "", "Users", "File folder", ""),
                ]
            )
            + '<div id="sel" class="abs" style="right:26px;bottom:20px;background:#1769aa;'
            'color:#fff;border-radius:8px;padding:8px 26px;font-size:26px">Select Folder</div>',
            640,
            300,
            980,
            430,
            'data-in="2" data-out="3"',
        )
        + cursor(
            [
                ["1", "#comp"],
                ["1+5", "#addp", 0.4, 1],
                ["2+4", "#w2", 0.3, 1],
                ["2+8", "#sel", 0.5, 1],
                ["3+1.5", "#pr", 0.5, 1],
            ]
        ),
        "app",
    )
    add(
        "perms",
        ch,
        [
            "Before we give it work, look at one more control. Just below the message box is the "
            "permissions setting. It decides when ChatGPT has to stop and ask you.",
            "Ask for Approval means it asks before it edits files outside your project, or uses "
            "the internet. This is what we suggest while you are learning. You see each request, "
            "and you learn what it is doing.",
            "Approve for Me sends those requests to an automatic reviewer, and only stops for the "
            "ones that look risky. At the moment this is the default, so you may need to change "
            "it.",
            "Full Access removes the limits. It can use the internet, and any file on your "
            "computer. You do not need that for this course, so leave it off.",
            "Notice what this means. Even with Ask for Approval, it can create and change files "
            "inside the project folder without asking. That is another reason we keep originals "
            "and copies in separate folders.",
            "When it does ask, read the request. If you do not understand it, say so. Ask it to "
            "explain what the command does before you say yes.",
        ],
        app(
            composer='<div class="ph">Ask for anything</div>',
            title="Decide when it has to ask you",
            overlay='<div class="menu" style="left:420px;top:330px;width:900px" data-in="0+6">'
            '<div data-on="1..2,4..9">Ask for approval<small>Always ask to edit external files '
            'and use the internet</small></div><div data-on="2..3">Approve for me<small>Only ask '
            'for actions detected as potentially unsafe</small></div><div data-on="3..4">Full '
            "access<small>Unrestricted access to the internet and any file on your computer"
            "</small></div></div>" + ring(410, 745, 330, 58, "0+2", "1"),
        )
        + cursor([["0+3", "#comp"], ["0+5.6", "#perm", 0.4, 1]]),
        "app",
    )
    add(
        "privacy",
        ch,
        [
            "One important point about privacy. The app works with files on your computer, but "
            "the thinking happens on OpenAI's servers. When ChatGPT reads a file to answer you, "
            "that content is sent over the internet.",
            "The course models are public, so there is no problem here. For client work, check "
            "your contract and your company's policy first. Look at the data controls in your "
            "ChatGPT settings too, and never give it passwords.",
        ],
        heading("What it reads is sent to OpenAI")
        + rows(
            [
                (0, "Course models", "Public example projects. Fine to use"),
                (1, "Client models", "Check your contract and company policy first"),
                ("1+6", "Your settings", "Review data controls in ChatGPT settings"),
                ("1+9", "Passwords", "Never put them in a prompt or a project folder"),
            ]
        ),
    )

    # --------------------------------------------------------- simple examples
    ch = "First examples"
    text1 = (
        f"Look in this folder and explain what each file is for. Do not change anything.\n{BEAVER}"
    )
    typed1, sent1 = prompt(text1, "2+1", "3", 26)
    answer1 = (
        '<div data-in="4"><b class="b">Single Bridge, Example 2.</b> A steady-flow model of '
        "Beaver Creek at Kentwood.</div>"
        '<table class="t"><tr data-in="4+1"><td>BEAVCREK.prj</td>'
        '<td>The project file. It lists the other files.</td></tr><tr data-in="4+3">'
        "<td>BEAVCREK.g01</td><td>Geometry: 14 cross sections and one bridge.</td></tr>"
        '<tr data-in="4+5"><td>BEAVCREK.f01</td><td>Three flows: 25-year, 100-year, and the May '
        '1974 flood at 14,000 cfs.</td></tr><tr data-in="4+7"><td>BEAVCREK.p01</td><td>The plan, '
        'using the pressure/weir method at the bridge.</td></tr><tr data-in="5"><td>BCREEK.BMP'
        "</td><td>An aerial photo of the bridge.</td></tr></table>"
    )
    add(
        "ex1",
        ch,
        [
            "Time to try it. Everything from here on uses examples that were prepared ahead of "
            "time by an AI agent, using the prompts you see and the real course files. The app "
            "screens are drawings. When you run these prompts yourself, the wording and the look "
            "of the results will be different.",
            "The first one is simple. We point ChatGPT at a folder, and ask what is in it.",
            "Here is the prompt. Look in this folder and explain what each file is for. Do not "
            "change anything. Then we give it the folder path.",
            "Send it, and watch. You will see it list the files, open them, and read them. This "
            "is what people mean by an agent. It does not answer from memory. It takes steps, "
            "looks at what it finds, and decides what to do next.",
            "And here is the answer. It is a steady flow model with 14 cross sections and one "
            "bridge. There are three flow profiles: a 25-year flow, a 100-year flow, and the "
            "flood of May 1974, at 14,000 cubic feet per second.",
            "It even found an old aerial photo of the bridge, sitting in the project folder.",
            "Think about the last time someone handed you a model with no notes. This is a very "
            "good first question to ask.",
        ],
        app(
            messages=sent1
            + steps(
                [
                    ("3+3", "Listed 7 files"),
                    ("3+5", "Read the project, plan, and flow files"),
                    ("3+7", "Opened the geometry file, read only"),
                ]
            )
            + answer1,
            tall=typed1,
            slim=True,
            title="Point it at a folder",
        ).replace(DRAWN, PREPARED)
        + f'<div class="win" style="left:900px;top:200px;width:860px" data-in="5+1" data-out="6">'
        f'<img src="{bridge}" style="width:860px;display:block"></div>',
        "app",
    )
    add(
        "path",
        ch,
        [
            "How do you get a folder path? In File Explorer, right-click any folder, and choose "
            "Copy as Path. Then paste it into your prompt.",
            "This also works for folders outside the project. Say you have a model in a different "
            "place on your C drive. Paste the path, and tell ChatGPT what you want to know. The "
            "app may ask for your permission first.",
            "If you plan to do a lot of work in that folder, add it as its own project.",
        ],
        heading("Copy a folder path from File Explorer")
        + DRAWN
        + window(
            "C:\\Projects",
            file_rows(
                [
                    ("q1", "", "Bridge Replacement", "File folder", ""),
                    ("q2", "", "Mill Creek Model", "File folder", "0+3"),
                    ("q3", "", "Subdivision Drainage", "File folder", ""),
                ]
            ),
            110,
            180,
            1000,
            330,
        )
        + '<div class="menu" style="left:560px;top:320px;width:330px" data-in="0+4" data-out="1">'
        '<div>Open</div><div id="cp" data-on="0+5.4">Copy as path</div><div>Properties</div></div>'
        + '<div class="win" style="left:110px;top:590px;width:1700px;height:190px;padding:32px 40px;'
        'font-size:34px" data-in="1"><span data-type="1+1" data-cps="34">Which plan files are in this '
        "folder, and which HEC-RAS version last saved them? &quot;C:\\Projects\\Mill Creek Model&quot;"
        "</span></div>"
        + cursor([["0+1", 900, 560], ["0+3.4", "#q2", 0.45, 1], ["0+6", "#cp", 0.5, 1]]),
        "app",
    )
    text2 = (
        "Plot the cross section just upstream of the bridge. Add the observed May 1974 water "
        "level from the flow file. Label the units. Save the plot in outputs."
    )
    typed2, sent2 = prompt(text2, "1", "3", 24)
    add(
        "ex2",
        ch,
        [
            "Reading is useful, but it can also make things. Let us ask for a plot.",
            "Plot the cross section just upstream of the bridge. Add the observed May 1974 water "
            "level from the flow file. Label the units. Save the plot in outputs.",
            "Look at how that prompt is built. It says what to make, where the data comes from, "
            "how it should be labeled, and where to put it. That is most of what good prompting "
            "is.",
            "Behind the scenes, it writes a short Python program, runs it, and checks the "
            "picture. You do not have to read the program, but it is there if you want to.",
            "If the first attempt fails, it usually reads the error message and tries again.",
            "Here is the ground line at river station 5.41. You can see the channel, and the "
            "wide floodplain on both sides.",
            "And here is the water level that was observed in 1974, at 217.8 feet. Almost "
            "all of this cross section was under water.",
            "Now you check it. Open the same cross section in HEC-RAS, and compare. That takes "
            "one minute, and it is how you build trust in the tool.",
        ],
        app(
            messages=sent2
            + steps(
                [("3+3", "Wrote and ran a short Python program"), ("4", "Checked the saved image")]
            )
            + f'<div style="margin-top:6px">{cross_section(xs, 217.8, ("5", "6"))}</div>',
            tall=typed2,
            slim=True,
            title="Ask it to make something",
        ).replace(DRAWN, PREPARED),
        "app",
    )

    text5 = "Shade the area below the water level. Mark the left and right bank stations."
    typed5, sent5 = prompt(text5, "1", "2", 22)
    text6 = "Which file did the water level come from?"
    add(
        "followup",
        ch,
        [
            "You will rarely get exactly what you want the first time, and that is fine. You do "
            "not need to start again. Just reply in the same chat.",
            "For example: Shade the area below the water level. Mark the left and right bank "
            "stations.",
            "It still has the plot, the program, and the conversation, so it changes only what "
            "you asked for. And here is the new version.",
            "You can also reply with a question. Which file did the water level come from? The "
            "answer is the flow file, and now you know where to check it.",
            "If you see it going in the wrong direction, you do not have to wait. Press the stop "
            "button, and tell it what to do instead.",
            "And you can ask for an explanation at your own level. Explain it like I know "
            "HEC-RAS, but not Python. That is a perfectly good prompt. Nobody is grading you on "
            "how you write it.",
        ],
        app(
            messages=sent5
            + f"<div>{cross_section(xs, 217.8, ('0', '0'), '2+2')}</div>"
            + f'<div class="u" data-in="3+2" style="margin-top:4px">{text6}</div>'
            + '<div data-in="3+5">BEAVCREK.f01, observed water surface at river station 5.41.</div>',
            tall=typed5.replace('comp tall"', 'comp tall brief" data-in="1"'),
            composer='<div class="ph">Ask for a change</div>',
            title="Reply to improve the result",
            slim=True,
        ).replace(DRAWN, PREPARED),
        "app",
    )

    # ------------------------------------------------------------ davis example
    ch = "Example: a model you can fly through"
    text3 = (
        "Build a 3D viewer I can open in my browser. Use the Davis geometry file and terrain. Show "
        "the ground, every pipe, and every node. Let me turn it, zoom, and fade the ground. Then check "
        "every pipe for an uphill slope and highlight what you find. Read from data only. Save the "
        "viewer in outputs."
    )
    typed3, sent3 = prompt(text3, "1", "4", 22)
    add(
        "davis_prompt",
        ch,
        [
            "Those were warm-ups. Now let us give it a job that would take most of us days.",
            "Build a 3D viewer I can open in my browser. Use the Davis geometry file and terrain. "
            "Show the ground, every pipe, and every node.",
            "Let me turn it, zoom, and fade the ground. Then check every pipe for an uphill "
            "slope, and highlight what you find.",
            "That is one prompt. Think about what is hiding inside it.",
            "It has to find the pipe network inside an HDF file, and work out which table holds "
            "the inverts. It has to read the terrain, and line up the coordinates. It has to "
            "write a 3D graphics program. And then it has to do a quality check on 132 pipes.",
            "You do not tell it those steps. It works them out, and that is the agent part. "
            "Here is the result.",
        ],
        app(
            messages=sent3
            + steps(
                [
                    ("4+1", "Found the pipe network tables in the geometry HDF"),
                    ("4+5", "Read the terrain and matched the coordinates"),
                    ("4+9", "Wrote the 3D viewer"),
                    ("4+12", "Compared the invert elevations of 132 pipes"),
                    ("5", "Saved outputs/davis_storm_system_3d.html"),
                ]
            ),
            tall=typed3,
            slim=True,
            title="One prompt, many steps",
        ).replace(DRAWN, PREPARED),
        "app",
    )
    add(
        "davis_clip",
        ch,
        [
            "This is the ground surface around Davis, straight from the model terrain. The land "
            "is very flat, so the heights are stretched 25 times to make them visible. You can "
            "see the street pattern in the surface.",
            "Now fade out the ground, and there is the storm drain network underneath. It is "
            "about 15 miles of pipe. The thicker, lighter pipes are the large trunk lines, up to "
            "six feet across. The thin blue ones are the small branches.",
            "The white posts are the manholes and inlets. Each one runs from the bottom of the "
            "structure up to the ground surface.",
            "Everything drains toward this orange box. That is the pump station, next to the "
            "deepest structure in the system, which is about 26 feet deep.",
            "And here is the most useful part. It checked every pipe, and marked eight in orange. "
            "In those eight, the downstream end is higher than the upstream end.",
            "The largest is pipe 64, which rises about six tenths of a foot over 489 feet. "
            "Three of the others rise by a tenth of a foot or less.",
            "Is that a mistake in the model? Maybe, or maybe not. Pipes settle, and surveys have "
            "errors. Sometimes a pipe really was built that way.",
            "ChatGPT cannot tell you which it is. But it can hand you a list of eight pipes to "
            "look at, instead of 132. That is the kind of help we are after.",
        ],
        clip(
            frames,
            [
                ["0", 0],
                ["1", 0.13],
                ["2", 0.32],
                ["3", 0.4],
                ["4", 0.54],
                ["4+7", 0.72],
                ["7", 0.93],
                ["7+9", 1],
            ],
        )
        + PREPARED
        + lower_third("Ground surface, heights stretched 25 times", "0", "1")
        + lower_third("132 pipes, about 15.3 miles", "1+2", "2")
        + lower_third("133 nodes, drawn from invert to ground", "2", "3")
        + lower_third("Pump station. The deepest node is 26.3 ft deep", "3", "4")
        + lower_third("8 pipes with an adverse slope", "4+2", "6")
        + lower_third("A finding to review, not a verdict", "6"),
        "dark",
    )

    # ------------------------------------------------------------ gauge example
    ch = "Example: from a question to a flood study"
    text4 = (
        "The Beaver Creek model includes a flood from May 1974 near Kentwood, Louisiana. Find a USGS "
        "stream gauge in that area with a long record. Download the annual peak flows. Estimate the "
        "2-year to 500-year floods. Show me which past floods matter most, and tell me what you are "
        "not sure about."
    )
    typed4, sent4 = prompt(text4, "1", "3", 25)
    add(
        "gauge_prompt",
        ch,
        [
            "One more. This time, the data is not even on your computer.",
            "The Beaver Creek model includes a flood from May 1974. So we ask ChatGPT to find a "
            "stream gauge in that area with a long record, download the annual peak flows, and "
            "estimate the 2-year to 500-year floods.",
            "And we add one more sentence at the end. Tell me what you are not sure about. That is one of "
            "the most useful things you can put in a prompt.",
            "It finds the Tangipahoa River at Robert, Louisiana, and gets the record directly "
            "from the U.S. Geological Survey. It reads 87 years of annual peaks, fits a "
            "log-Pearson type 3 distribution, and draws the results.",
        ],
        app(
            messages=sent4
            + steps(
                [
                    ("3+1", "Searched USGS stream gauges near Kentwood, Louisiana"),
                    ("3+3", "Chose 07375500, Tangipahoa River at Robert, LA"),
                    ("3+6", "Downloaded annual peaks, 1939 to 2025"),
                    ("3+9", "Set aside one 1921 entry that has no flow value"),
                    ("3+11", "Fitted a log-Pearson type 3 distribution"),
                ]
            ),
            tall=typed4,
            slim=True,
            title="Start with a question",
        ).replace(DRAWN, PREPARED),
        "app",
    )
    add(
        "gauge_chart",
        ch,
        [
            "Here is the record.",
            "Each bar is the largest flow in one year, from 1939 to 2025. In most years, the peak "
            "is below 25,000 cubic feet per second.",
            "Then look at 2016. In August of that year, this river reached 120,000 cubic feet per "
            "second. The next largest peak, in 1983, was 85,000.",
            "And here is 1974. The peak that year came on May 23rd. The timing fits the flood in "
            "the Beaver Creek model, but the same month does not prove it was the same storm. That is "
            "something you would check.",
        ],
        heading("Annual peak flow, Tangipahoa River at Robert, Louisiana (cfs)")
        + flood_bars(flood["series"])
        + '<div class="abs mut" style="left:110px;top:890px;font-size:25px">Source: USGS 07375500, '
        "annual peaks by water year, retrieved December 31, 2026. Some values may be provisional."
        "</div>",
    )
    lp, wo = flood["with_2016"], flood["without_2016"]

    def r3(v: float) -> str:
        """Round to three significant figures for display."""
        digits = len(str(int(v))) - 3
        return f"{round(v, -digits):,.0f}"

    table = "".join(
        f"<tr><td>{t}-year</td><td>{r3(wo[t])}</td><td><b>{r3(lp[t])}</b></td></tr>"
        for t in ("10", "50", "100", "500")
    )
    add(
        "gauge_table",
        ch,
        [
            "Now the interesting question. How much does that one flood change the answer?",
            "Without 2016, the estimate for the 100-year flood is about 59,000 cubic feet per "
            "second. With 2016 included, it is close to 74,000.",
            "One storm moved the 100-year estimate by about 25 percent. And even with it "
            "included, the 2016 flood is larger than the estimated 500-year flood.",
            "To be clear, you would not leave out a real flood in a real study. This comparison "
            "just shows how sensitive the answer is.",
            "It also told us what it is not sure about. This is a simple fit. It does not use a "
            "regional skew, or the full federal method, known as Bulletin 17C. It is a quick "
            "look, not a design value.",
            "But think about how you got there. You started with a question, and you ended with "
            "data, a plot, a comparison, and a list of things to check. You did not have to look "
            "up a single web address.",
        ],
        heading("One flood changes the estimate")
        + '<table class="abs" style="left:110px;top:220px;font-size:42px" data-in="1"><tr><th>Flood'
        "</th><th>Without 2016, cfs</th><th>With 2016, cfs</th></tr>"
        + table.replace("<td>", '<td style="padding:22px 110px 22px 0">')
        + "</table>"
        + '<div class="abs" style="left:1240px;top:240px;width:580px;font-size:34px">'
        '<div data-in="2" style="margin-bottom:34px"><b style="font:700 96px Inter Display">+25%'
        "</b><br>in the 100-year estimate, from one storm</div>"
        '<div data-in="4"><b class="b">Not included</b><br><span class="mut">Regional skew, '
        "Bulletin 17C method, confidence limits</span></div></div>"
        + '<div class="abs mut" style="left:110px;top:780px;font-size:27px;width:1600px" '
        'data-in="3">Log-Pearson type 3, method of moments, station skew. For illustration only. '
        "Real floods stay in the record in a real study.</div>",
    )
    add(
        "ideas",
        ch,
        [
            "Now think about your own week. Where do you spend time on work that is slow, but not "
            "really difficult?",
            "Comparing two plans, and writing down what changed.",
            "Pulling the maximum water surface at forty cross sections into a spreadsheet.",
            "Going through the computation messages, looking for the ones that matter.",
            "Turning results into figures for a report, all in the same style.",
            "Or building a small tool that you and your coworkers can use again and again. We "
            "will do work like this in the lessons ahead.",
        ],
        heading("What would you hand over first?")
        + rows(
            [
                (1, "Compare", "Two plans, with a list of what changed"),
                (2, "Extract", "Results at many cross sections, into Excel"),
                (3, "Review", "Computation messages and model warnings"),
                (4, "Report", "Consistent figures and tables"),
                (5, "Build", "Small tools you can use again"),
            ]
        ),
    )

    # ----------------------------------------------------------------- models
    ch = "Choosing a model"
    add(
        "picker",
        ch,
        [
            "The last topic is a setting you will see every day: which model you use, and how "
            "hard it thinks.",
            "ChatGPT is the app. The model is the engine inside it. You can choose from several, "
            "using the control in the message box.",
            "Click it, and you can change two things. One is the model.",
            "The other is the reasoning effort. This is how much thinking the model does before "
            "it answers. The names go from Light, through Medium and High, to Extra High. Some "
            "plans and models show more levels, or fewer.",
            "Higher effort usually gives better results on hard problems. But it is slower, and "
            "it uses up more of your allowance.",
            "You can change both at any time, even in the middle of a chat. If an answer is weak, "
            "turn up the effort and ask again.",
        ],
        app(
            composer='<div class="ph">Ask for anything</div>',
            title="The model and reasoning effort control",
            overlay='<div class="menu" style="left:900px;top:120px;width:640px;padding:26px" '
            'data-in="2"><div style="font-size:24px" class="mut">Model</div>'
            '<div data-on="2..3">GPT-6.3 Astra</div><div class="on">GPT-6.2 Sol ✓</div>'
            '<div data-on="2..3">GPT-6.1 Terra</div><div data-on="2..3">GPT-6 Luna</div>'
            '<div style="font-size:24px;margin-top:8px" class="mut">Reasoning effort</div>'
            '<div style="position:relative;height:52px;margin:6px 18px;background:#e3e9eb;'
            'border-radius:26px;padding:0"><div class="fill" data-grow="3+2" style="position:absolute;'
            'left:0;top:0;height:52px;width:36%;background:#1769aa;border-radius:26px;padding:0">'
            '</div></div><div style="display:flex;justify-content:space-between;font-size:23px">'
            "<span>Light</span><span>Medium</span><span>High</span><span>Extra High</span></div>"
            "</div>" + ring(1200, 668, 312, 62, "1+4", "2"),
        )
        + cursor([["1+4", "#comp"], ["2", "#model", 0.5, 1]]),
        "app",
    )
    source = (
        "Sources: Artificial Analysis Intelligence Index v5.1.1, highest effort setting; OpenAI API "
        "list prices per 1 million tokens. Read December 31, 2026."
    )
    add(
        "index",
        ch,
        [
            "So how do the models compare? There is an independent company called Artificial "
            "Analysis that tests AI models and publishes the results.",
            "Their Intelligence Index combines nine tests, covering coding, science, and "
            "professional work, into one score. Higher is better. These are the scores on "
            "December 31st, 2026, with each model at its highest effort.",
            "GPT-6.3 Astra is the most capable of these four. It scores 61.",
            "GPT-6.2 Sol scores 54.",
            "GPT-6.1 Terra scores 47.",
            "And GPT-6 Luna, the small and fast one, scores 24.",
            "Now look at the price. When companies build software on these models, they pay per "
            "token. A token is a small piece of text. We will explain tokens properly in the next "
            "lesson. For now, just compare the numbers. Prices are for one million tokens. Input "
            "is what the model reads, and output is what it writes.",
            "Astra costs 8 dollars for input, and 40 for output. Sol is 2 and 10. Terra is 1 and "
            "5. And Luna is 10 cents for input, and 50 cents for output.",
            "So for the same amount of output, Astra costs 80 times as much as Luna, and four "
            "times as much as Sol.",
            "That is the general pattern. The big models at the leading edge, often called "
            "frontier models, cost more to run than the smaller ones.",
        ],
        heading("Capability and cost")
        + model_table()
        + f'<div class="abs mut" style="left:110px;top:860px;font-size:25px;width:1700px">{source}'
        "</div>",
    )
    add(
        "effort",
        ch,
        [
            "Effort matters too. Here are the same four models, from low effort on the left to "
            "maximum effort on the right.",
            "Every line goes up. More thinking gives a better score, for all four of them.",
            "And look at this. Astra at medium effort gets the same score as Sol at maximum "
            "effort.",
            "And Sol at high effort scores better than Terra at maximum. So the most expensive "
            "setting is not always the one you need.",
            "There is a cost in time as well. In these tests, Astra took a little over one minute "
            "per task at low effort, and almost 18 minutes at maximum.",
            "One caution. No single score tells you how well a model does hydraulics. None of "
            "these nine tests is about HEC-RAS. Use the index as a rough guide, and judge by the "
            "work you get.",
        ],
        heading("More effort raises the score")
        + effort_lines()
        + '<div class="abs mut" style="left:110px;top:965px;font-size:25px">Artificial Analysis '
        "Intelligence Index v5.1.1. Read December 31, 2026.</div>",
    )
    add(
        "choose",
        ch,
        [
            "Now, do you pay those token prices? With a ChatGPT subscription, no. You pay the "
            "monthly price, and you get a usage allowance.",
            "But the choice still matters, because models use up the allowance at different "
            "rates. OpenAI's own estimate for the Plus plan is 18 to 150 messages with Astra in "
            "five hours, and 350 to 3,000 with Luna.",
            "Here is a simple way to choose. Start with Sol, at medium effort. OpenAI recommends "
            "Sol for most tasks, and it is what we suggest for this course.",
            "Move up to Astra when a job is complicated, like the 3D viewer, or when Sol gets "
            "stuck.",
            "Move down to Luna for small, repetitive jobs, like renaming files or reformatting a "
            "table.",
            "Terra is in between. OpenAI suggests it for work with images, such as charts and "
            "screenshots.",
            "Model names and prices change quickly. By the time you watch this, there may be new "
            "ones. The idea stays the same. Match the model to the difficulty of the job.",
        ],
        heading("Match the model to the job")
        + rows(
            [
                (2, "GPT-6.2 Sol", "Start here, at medium effort. Good for most tasks"),
                (3, "GPT-6.3 Astra", "Complicated jobs, or when Sol gets stuck"),
                (4, "GPT-6 Luna", "Small, repetitive jobs"),
                (5, "GPT-6.1 Terra", "Work with charts, images, and screenshots"),
            ]
        )
        + '<div class="abs mut" style="left:110px;top:720px;font-size:30px;width:1650px" data-in="1">'
        "Estimated messages on Plus per five hours: Astra 18 to 150, Sol 17 to 180, Terra 35 to 285, "
        "Luna 350 to 3,000. These vary by task, and weekly limits may also apply. Source: OpenAI, "
        "December 31, 2026.</div>",
    )

    # ------------------------------------------------------------------ close
    ch = "Good habits and next steps"
    add(
        "habits",
        ch,
        [
            "Before we finish, here are four habits that will save you trouble.",
            "One. Say what you want, where the data is, and where the result should go.",
            "Two. Work on copies. Keep your original models somewhere the AI has no reason to "
            "touch.",
            "Three. Ask for evidence. Which file did this number come from? What are the units? "
            "What did you not check?",
            "Four. Check the result yourself, in HEC-RAS. AI can be wrong, and it can sound very "
            "sure of itself when it is. Your name goes on the work, not the name of the software.",
        ],
        heading("Four habits")
        + rows(
            [
                (1, "1. Be specific", "What to make, from which data, saved where"),
                (2, "2. Use copies", "Never risk an original model"),
                (3, "3. Ask for evidence", "Source file, units, and what was not checked"),
                (4, "4. Check it yourself", "You are responsible for the result"),
            ],
            column=520,
        ),
    )
    add(
        "homework",
        ch,
        [
            "Here is what to do before the next lesson.",
            "Install HEC-RAS 7.0.1, and download the course folder.",
            "Run Setup Course, then Run Models, and make sure you see PASS.",
            "Install the ChatGPT desktop app, and add the course folder as a local project.",
            "Then try your first prompt. Ask it to explain the files in the Beaver Creek folder, "
            "without changing anything. The prompt is on the screen, so pause and copy it.",
            "If something does not work, you now have a good helper. Paste the error message into "
            "ChatGPT, and ask what it means.",
        ],
        heading("Before the next lesson")
        + rows(
            [
                (1, "Install", "HEC-RAS 7.0.1 and the course folder"),
                (2, "Run", "Setup Course, then Run Models. Look for PASS"),
                (3, "Connect", "ChatGPT desktop app, course folder as a local project"),
            ]
        )
        + '<div class="win" style="left:110px;top:600px;width:1700px;padding:28px 38px" data-in="4">'
        '<div class="mut" style="font-size:25px">Your first prompt</div><div style="font-size:33px;'
        'margin-top:8px">Look in this folder and explain what each file is for. Do not change '
        f'anything.<br><span class="mono" style="font-size:27px">{BEAVER}</span></div></div>',
    )
    add(
        "end",
        ch,
        [
            "In lesson two, we look at how a large language model works: what a token is, why these models "
            "are so good with language and code, and why they sometimes make things up. "
            "Once you know that, you will get much better results from them.",
            "Thanks for watching. Get your setup done, try that first prompt, and we will see you "
            "in the next lesson.",
        ],
        backdrop + '<div class="abs" style="left:110px;top:330px" data-in="0"><div class="mut" '
        'style="font-size:42px">Next</div><h1 style="font-size:92px;margin-top:14px">Lesson 2: How large'
        '<br>language models work</h1></div><div class="abs mut" style="left:114px;top:700px;'
        f'font-size:34px" data-in="1">{COURSE}</div><div class="abs mut" style="left:114px;top:800px;'
        'font-size:25px;width:1500px" data-in="1">Narrated with a synthetic voice. App screens are '
        "simplified drawings. Examples were prepared with an AI agent from public HEC-RAS example "
        "projects and USGS data. Not produced or endorsed by OpenAI or USACE.</div>",
        "dark",
    )
    return out


if __name__ == "__main__":
    import sys

    all_scenes = scenes(Path(sys.argv[1]).resolve())
    words = sum(len(s.split()) for scene in all_scenes for s in scene.say)
    print(len(all_scenes), "scenes", sum(len(s.say) for s in all_scenes), "beats", words, "words")
