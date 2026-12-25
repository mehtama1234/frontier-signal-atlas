#!/usr/bin/env python3
"""Hand-made house-style artwork for the slide decks, drawn at build time with the house kit's drawkit.

Every drawing uses the house isometric line style (warm paper, ink lines) and at most ONE rust part: the thing the deck
is about. Drawings carry no numbers, so each is labelled Illustrative. Text in them is HTML callouts at 14px or more,
and they use only CSS tokens, so dark mode needs no second drawing.

Where the artwork came from (see ART_SOURCES):
  reused   house_figures.atlas_system_figure, engine/house_pages.studio_figure (already house style)
  adapted  the five pillar plates in scripts/iso25d_illustrations.py (same parts and story, redrawn in the house kit,
           without the teal and blue fills, so they follow the token colours and dark mode)
  new      the deck icons (the house kit had no icon set)
Standard library only.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KIT = ROOT / "site" / "house-kit"
for p in (str(KIT), str(ROOT / "scripts"), str(ROOT / "engine")):
    if p not in sys.path:
        sys.path.insert(0, p)

from drawkit.scene import Scene, defs  # noqa: E402

LABELS_OK = ("Measured", "Simulated", "Planning estimate", "Assumed", "Not known", "Illustrative")


def art_defs() -> str:
    """The shared hatch patterns: once per page, before the first drawing."""
    return defs()


# ---------------------------------------------------------------- pillar scenes (adapted)


def reasoning_scene(n: int = 1, focus: bool = True) -> str:
    """DECK-01. Many tries go in; a strict pass-fail check lets one through; checked answers feed training data.
    Adapted from the 'verifiable-reasoning-and-data-flywheels' plate: candidate towers, a verifier arch, a stepped deck."""
    S = Scene(14, gp=False)
    S.slab(-1, -1, 27, 13, .5, grid=2)
    f = "focus" if focus else ""
    # three candidate answers of different heights
    for i, (y, h) in enumerate(((0.5, 2.0), (4.5, 3.0), (8.5, 1.6))):
        S.sub(f"try {i + 1}")
        S.shadow(0.5, y, 2.6, 2.6, .7, .7)
        S.box(0.5, y, .5, 2.6, 2.6, h, key=10 + i)
        for j in range(int(h / .6)):
            S.line((0.5, y + .4, .9 + j * .6), (0.5, y + 2.2, .9 + j * .6), "lq", key=10.2 + i)
    # the paths: two stop at the check (dashed), one passes through (solid)
    S.line((3.2, 1.8, 1.6), (9.4, 3.6, 1.6), "dash", key=5)
    S.line((3.2, 9.8, 1.4), (9.4, 8.4, 1.4), "dash", key=5)
    S.line((3.2, 5.8, 2.2), (17.5, 5.8, 2.2), "ln", key=5)
    # the pass-fail check: an arch of two posts and a beam (the one thing in focus)
    S.sub("pass-fail check")
    S.box(10, 2.2, .5, 1.6, 1.8, 5, cls=f, key=20)
    S.box(10, 7.8, .5, 1.6, 1.8, 5, cls=f, key=21)
    S.box(10, 2.2, 5.5, 1.6, 7.4, .9, cls=f, key=22)
    if focus:
        S.halo((10.8, 5.9, .5), 5.2, key=9)
    # checked answers stacked as training data
    S.sub("training data")
    for k, (o, w) in enumerate(((0, 6), (.8, 4.4), (1.6, 2.8))):
        S.box(18 + o, 2 + o, .5 + k * 1.1, w, 7.8 - 2 * o, 1.1, key=30 + k)
    S.line((22, 10.6, .6), (2, 11.6, .6), "dash", key=4)
    S.callout((1.8, 5.8, 3.6), -40, -70, "A", "Many tries", side="above")
    S.callout((10.8, 5.9, 6.4), 20, -70, "1", "Strict pass-fail check", state="focus" if focus else "", side="above")
    S.callout((21, 6, 3.8), 70, -30, "B", "Checked answers become training data", side="right")
    return S.figure(
        "Three tries go to a pass-fail arch; only one passes and joins a stack of checked training data",
        "Illustrative", n=n,
        caption="A strict check picks which tries become training data",
        labels_ok=LABELS_OK,
    )


def memory_scene(n: int = 1, focus: bool = True) -> str:
    """DECK-02. A memory stack beside the chip, wires to it, and math cores that wait.
    Adapted from the 'memory-bandwidth-serving-and-hardware-codesign' plate: memory tower, lanes, a 2x2 core block."""
    S = Scene(14, gp=False)
    S.slab(-1, -1, 26, 14, .5, grid=2)
    f = "focus" if focus else ""
    # the package the parts sit on
    S.box(1, 1, .5, 22, 10, .5, key=6)
    # the memory stack: thin layers, the one thing in focus (the chip waits on it)
    S.sub("memory stack")
    for k in range(6):
        S.box(2, 3, 1 + k * .7, 4, 4, .7, cls=f, key=20 + k)
    if focus:
        S.halo((4, 5, 1), 3.6, key=9)
    # the wires: thin lanes from the stack to the chip
    S.sub("wires")
    for j in range(4):
        S.box(6.4, 3.4 + j * .9, 1.05, 6.2, .35, .2, key=12 + j * .01)
    # the chip: a flat die with a 2x2 block of math cores
    S.sub("math cores")
    S.box(13, 2.5, 1, 8.5, 6.5, .6, key=30)
    for a in range(2):
        for b in range(2):
            S.box(13.8 + a * 3.9, 3.2 + b * 3, 1.6, 3.2, 2.4, 1.2, key=31 + a + b * .1)
    S.callout((4, 5, 5.2), -50, -60, "1", "Memory stack (HBM)", state="focus" if focus else "", side="above")
    S.callout((9.5, 5, 1.3), 10, 70, "A", "Wires to the chip", side="below")
    S.callout((19, 6, 2.8), 70, -50, "B", "Math cores that wait for data", side="right")
    return S.figure(
        "A memory stack beside a chip, joined by thin wires; the four math cores on the chip wait for data from the stack",
        "Illustrative", n=n,
        caption="The chip's math cores wait on data from the memory stack beside them",
        labels_ok=LABELS_OK,
    )


def code_gate_scene(n: int = 1, focus: bool = True) -> str:
    """DECK-03. Written rules and tests, an automatic check, then a small merge into the main code.
    Adapted from the 'ai-native-software-factories-and-vericoding' plate: rules slab, compiler and sandbox, merge gate."""
    S = Scene(14, gp=False)
    S.slab(-1, -1, 28, 12, .5, grid=2)
    f = "focus" if focus else ""
    # the rules and tests: a ruled sheet on a low desk
    S.sub("rules and tests")
    S.shadow(0, 2, 5, 6, .7, .7)
    S.box(0, 2, .5, 5, 6, 1.2, key=10)
    for j in range(4):
        S.line((.6, 3 + j * 1.2, 1.71), (4.4 - (j == 3) * 1.6, 3 + j * 1.2, 1.71), "ln", key=10.5)
    S.line((5.2, 5, 1.2), (8.8, 5, 1.2), "ln", key=5)
    # the automatic check: a closed box with a slot in and a slot out (the one thing in focus)
    S.sub("automatic check")
    S.box(9, 2, .5, 6, 6, 3.4, cls=f, key=20)
    S.flat([(9 - .001, 4.2, 1.2), (9 - .001, 5.8, 1.2), (9 - .001, 5.8, 1.9), (9 - .001, 4.2, 1.9)], "fd", key=20.5)
    if focus:
        S.halo((12, 5, .5), 4.6, key=9)
    S.line((15.2, 5, 1.2), (18.8, 5, 1.2), "ln", key=5)
    # a change the check stopped: a dashed path that ends at the box
    S.line((12, 9.6, .6), (12, 8.2, .6), "dash", key=5)
    S.ghost(10.8, 9.8, .5, 2.4, 1.6, 1, key=4)
    # the main code: a tall block with one small new layer on top
    S.sub("main code")
    S.box(19, 2.5, .5, 5, 5, 3.2, key=30)
    S.box(19.6, 3.1, 3.7, 3.8, 3.8, .6, key=31)
    S.callout((2.5, 5, 1.8), -30, 50, "A", "Written rules and tests", side="below")
    S.callout((12, 5, 4), 0, -80, "1", "Automatic checks", state="focus" if focus else "", side="above")
    S.callout((21.5, 5, 4.3), 60, -40, "B", "Small merge into the main code", side="right")
    S.callout((12, 10.6, 1.5), 40, 60, "C", "Change stopped", "Not merged", state="notrun", side="below", phone=False)
    return S.figure(
        "Rules and tests feed an automatic check box; a change that fails stops there, one that passes adds a thin layer to the main code",
        "Illustrative", n=n,
        caption="Code changes pass automatic checks before a small merge",
        labels_ok=LABELS_OK,
    )


def robot_arm_scene(n: int = 1, focus: bool = True) -> str:
    """DECK-04. A robot arm with a wrist that gives way, a camera, and a peg going into a hole.
    Adapted from the 'world-models-and-embodied-physical-control' plate: scene memory, camera check, force fence."""
    S = Scene(15, gp=False)
    S.slab(-1, -1, 22, 15, .5, grid=2)
    f = "focus" if focus else ""
    # the base and the two arm links
    S.sub("arm")
    S.cyl("z", (3, 7), 1.8, .5, 2.2, key=10)
    S.cyl("z", (3, 7), .9, 2.2, 3.4, key=11)
    S.prism((3, 7, 3.2), (8, 7, 8.5), {"w": 1.1, "h": 1.1}, key=12)
    S.ball((8, 7, 8.5), .8, key=13)
    S.prism((8, 7, 8.5), (12.6, 7, 6.2), {"w": .9, "h": .9}, key=14)
    # the wrist that gives way above a set force: a stack of discs (the one thing in focus)
    S.sub("wrist")
    for k in range(4):
        S.cyl("z", (12.8, 7), .75 if k % 2 else .95, 5.8 - k * .45, 5.45 - k * .45, cls=f, key=20 + k * .01)
    # the gripper and the peg
    S.sub("gripper")
    S.box(12.1, 6.2, 3.6, 1.4, .35, 1.0, key=24)
    S.box(12.1, 7.45, 3.6, 1.4, .35, 1.0, key=24.1)
    S.cyl("z", (12.8, 7), .45, 2.4, 4.2, key=24.2)
    # the part with the hole
    S.sub("part")
    S.box(10.5, 4.7, .5, 4.6, 4.6, 1.6, key=5)
    S.flat([(12.8 + .55 * math.cos(t / 12 * 6.2832), 7 + .55 * math.sin(t / 12 * 6.2832), 2.101)
            for t in range(12)], "fd", key=5.5)
    # the camera on a post that watches the contact
    S.sub("camera")
    S.cyl("z", (17, 2), .3, .5, 7, key=8)
    S.box(16.2, 1.4, 7, 1.6, 1.2, 1, key=8.1)
    S.line((16.6, 2.6, 7.2), (12.8, 7, 2.4), "dash", key=7)
    if focus:
        S.halo((12.8, 7, .5), 3.2, key=9)
    S.callout((3, 7, 2.2), -50, 40, "A", "Robot arm", side="left")
    S.callout((12.8, 7, 5.6), 110, 40, "1", "Wrist that gives way", state="focus" if focus else "", side="right")
    S.callout((14, 9.3, 1.2), 40, 50, "B", "Peg and hole", side="below")
    S.callout((17, 2, 8), -20, -50, "C", "Camera that checks the contact", side="above", phone=False)
    return S.figure(
        "A robot arm lowers a peg into a hole; its wrist is a stack of discs that gives way, and a camera on a post watches",
        "Illustrative", n=n,
        caption="A wrist that gives way lets the arm finish a tight fit",
        labels_ok=LABELS_OK,
    )


def furnace_scene(n: int = 1, focus: bool = True) -> str:
    """DECK-05. Candidate materials, a furnace that tests a few, and a short tray of working finds.
    Adapted from the 'geometry-invariants-and-scientific-discovery' plate: candidate rack, test funnel, results."""
    S = Scene(14, gp=False)
    S.slab(-1, -1, 27, 13, .5, grid=2)
    f = "focus" if focus else ""
    # a rack of candidate samples (small vials)
    S.sub("candidates")
    S.box(0, 1, .5, 6, 9, .8, key=10)
    for a in range(3):
        for b in range(4):
            S.cyl("z", (1.2 + a * 1.8, 2.2 + b * 2.1), .5, 1.3, 2.6, key=11 + a * .1 + b * .01)
    S.line((6.2, 5.5, 1.4), (9.8, 5.5, 1.4), "ln", key=5)
    # the furnace: a box with a door and a chimney (the one thing in focus)
    S.sub("furnace")
    S.box(10, 2, .5, 6, 7, 5, cls=f, key=20)
    S.flat([(10 - .001, 3.6, 1.2), (10 - .001, 7.4, 1.2), (10 - .001, 7.4, 4), (10 - .001, 3.6, 4)], "fd", key=20.5)
    S.cyl("z", (14.5, 3.5), .6, 5.5, 8, cls=f, key=21)
    if focus:
        S.halo((13, 5.5, .5), 5, key=9)
    S.line((16.2, 5.5, 1.4), (19.8, 5.5, 1.4), "ln", key=5)
    # the results tray: most cells empty, two finds
    S.sub("finds")
    S.box(20, 2, .5, 5, 7, .6, key=30)
    for a in range(2):
        for b in range(3):
            cx, cy = 21.2 + a * 2.4, 3.2 + b * 2.3
            if (a, b) in ((0, 1), (1, 2)):
                S.box(cx - .6, cy - .6, 1.1, 1.2, 1.2, .9, key=31 + a + b * .1)
            else:
                S.flat([(cx - .6, cy - .6, 1.101), (cx + .6, cy - .6, 1.101), (cx + .6, cy + .6, 1.101), (cx - .6, cy + .6, 1.101)], "tex", key=30.5)
    S.callout((3, 5.5, 2.6), -20, 80, "A", "Candidate materials", side="below")
    S.callout((13, 5.5, 5.6), 10, -90, "1", "Furnace test runs", state="focus" if focus else "", side="above")
    S.callout((22.5, 5.5, 1.6), 70, 40, "B", "The few that work", side="right")
    return S.figure(
        "A rack of candidate samples goes into a furnace; a tray after it holds the two that worked among empty cells",
        "Illustrative", n=n,
        caption="Each furnace run is costly, so the choice of what to test matters",
        labels_ok=LABELS_OK,
    )


# ---------------------------------------------------------------- icons (new)


def _icon(S: Scene, title: str) -> str:
    return S.svg(title, cls="dk dv-icon", pad=2)


def icon(name: str) -> str:
    """A small icon in the same line style: ink only, no rust, no text. name is one of ICON_NAMES."""
    S = Scene(3.2, gp=False)
    if name == "atlas":            # three lens blocks and the footing under them
        S.box(0, 0, 0, 10, 10, .8, key=0)
        for i, h in enumerate((3, 4, 2.4)):
            S.box(1 + i * 3, 1, .8, 2.4, 2.4, h, key=1 + i)
        S.box(1, 5.5, .8, 8, 3.5, 1.2, key=5)
    elif name == "check":          # a gate arch
        S.box(0, 0, 0, 10, 10, .6, key=0)
        S.box(3.5, 1.5, .6, 2.4, 1.8, 6, key=1)
        S.box(3.5, 6.7, .6, 2.4, 1.8, 6, key=2)
        S.box(3.5, 1.5, 6.6, 2.4, 7, 1.2, key=3)
    elif name == "memory":         # a stack of thin layers beside a flat chip
        S.box(0, 0, 0, 10, 10, .6, key=0)
        for k in range(5):
            S.box(1, 1, .6 + k * 1, 3.6, 3.6, 1, key=1 + k)
        S.box(5.6, 4.8, .6, 3.6, 4.4, .9, key=8)
    elif name == "code":           # a ruled sheet on a block with a slot
        S.box(0, 0, 0, 10, 10, .6, key=0)
        S.box(2, 2, .6, 6, 6, 3.4, key=1)
        for j in range(3):
            S.line((2.6, 3 + j * 1.5, 4.01), (7.4 - (j == 2) * 2, 3 + j * 1.5, 4.01), "ln", key=2)
    elif name == "arm":            # a base, two links and a wrist
        S.box(0, 0, 0, 10, 10, .6, key=0)
        S.cyl("z", (3, 5), 1.6, .6, 2, key=1)
        S.prism((3, 5, 2), (6, 5, 6.5), {"w": 1.2, "h": 1.2}, key=2)
        S.prism((6, 5, 6.5), (8.5, 5, 3.5), {"w": 1, "h": 1}, key=3)
        S.cyl("z", (8.6, 5), .9, 3.4, 2.4, key=4)
    elif name == "furnace":        # a box with a door and a chimney
        S.box(0, 0, 0, 10, 10, .6, key=0)
        S.box(2, 2, .6, 6, 6, 4.4, key=1)
        S.flat([(2 - .001, 3.5, 1.4), (2 - .001, 6.5, 1.4), (2 - .001, 6.5, 3.6), (2 - .001, 3.5, 3.6)], "fd", key=1.5)
        S.cyl("z", (6.5, 3.5), .7, 5, 7.5, key=2)
    elif name == "studio":         # three trays on a desk
        S.box(0, 0, 0, 10, 10, .6, key=0)
        for i, h in enumerate((1.6, 2.6, 1.2)):
            S.box(.8 + i * 3.1, 2, .6, 2.6, 6, h, key=1 + i)
    else:
        raise KeyError(name)
    return _icon(S, ICON_TITLES[name])


ICON_TITLES = {
    "atlas": "Icon: three lens blocks on one footing",
    "check": "Icon: a gate arch",
    "memory": "Icon: a memory stack beside a chip",
    "code": "Icon: a ruled sheet on a check box",
    "arm": "Icon: a robot arm",
    "furnace": "Icon: a furnace with a chimney",
    "studio": "Icon: three trays on a desk",
    "radar": "Icon: a 2x2 whitespace map with one focused block",
}
ICON_NAMES = tuple(ICON_TITLES)


def energy_sensing_scene(n: int = 1, focus: bool = True) -> str:
    """DECK-07. Grid power & silicon rack -> live physical/bio sensor array (focus) -> closed-loop verification."""
    S = Scene(14, gp=False)
    S.slab(-1, -1, 27, 13, .5, grid=2)
    f = "focus" if focus else ""
    # Station A: Grid Power & Silicon Rack
    S.sub("power and silicon")
    for k in range(3):
        S.box(1.0, 2.0 + k * 3.0, .5, 3.6, 2.2, 4.0, key=10 + k)
    # Station 1 (Focus): Physical, Energy & Bio Sensor Array
    S.sub("live sensor array")
    S.box(10.0, 2.5, .5, 4.6, 7.0, 1.4, cls=f, key=20)
    for row in (3.4, 6.2):
        S.box(11.0, row, 1.9, 2.6, 2.0, 2.6, cls=f, key=22)
    if focus:
        S.halo((12.3, 6.0, .5), 5.2, key=9)
    # Station B: Closed-Loop Lab / Field Verification Deck
    S.sub("closed-loop check")
    S.box(19.0, 2.4, .5, 5.2, 7.2, 2.2, key=30)
    S.box(20.2, 3.8, 2.7, 2.8, 4.4, 1.8, key=31)
    # Signal flow lines
    S.line((4.8, 6.0, 2.4), (9.8, 6.0, 2.4), "ln", key=5)
    S.line((14.8, 6.0, 2.4), (18.8, 6.0, 2.4), "ln", key=5)
    S.line((21.6, 10.2, .7), (2.8, 11.4, .7), "dash", key=4)
    S.callout((2.8, 6.0, 4.6), -36, -66, "A", "Power & silicon limits", side="above")
    S.callout((12.3, 6.0, 4.6), 16, -68, "1", "Live physical & bio sensors", state="focus" if focus else "", side="above")
    S.callout((21.6, 6.0, 4.6), 64, -30, "B", "Verified field & lab loop", side="right")
    return S.figure(
        "Power and silicon racks feed a focused physical and bio sensor array into a closed-loop verification station",
        "Illustrative", n=n,
        caption="Energy, sensing, and closed-loop verification converge into durable deep-tech moats",
        labels_ok=LABELS_OK,
    )


def tool_lock_scene(n: int = 1, focus: bool = True) -> str:
    """Agent Safety & Tool Locks: AI helper -> locked permission wall (focus) -> live bank/database tools."""
    S = Scene(14, gp=False)
    S.slab(-1, -1, 27, 13, .5, grid=2)
    f = "focus" if focus else ""
    # AI helper box on left
    S.sub("helper")
    S.box(1.2, 3.6, .5, 4.2, 4.8, 3.2, key=10)
    # Hard permission lock wall in middle (focus)
    S.sub("permission lock")
    S.box(10.6, 1.4, .5, 1.8, 9.2, 5.2, cls=f, key=20)
    if focus:
        S.halo((11.5, 6.0, .5), 5.0, key=9)
    # Live tools & signed log on right
    S.sub("live tools")
    S.box(19.0, 2.0, .5, 4.4, 3.4, 2.6, key=30)
    S.box(19.0, 6.6, .5, 4.4, 3.4, 2.6, key=31)
    # Blocked path (dashed) vs allowed path (solid)
    S.line((5.6, 4.6, 2.2), (10.4, 3.2, 2.2), "dash", key=5)
    S.line((5.6, 7.2, 2.2), (18.8, 8.2, 2.2), "ln", key=5)
    S.callout((3.3, 6.0, 3.8), -36, -64, "A", "AI helper asks to act", side="above")
    S.callout((11.5, 6.0, 5.8), 16, -64, "1", "Hard permission lock", state="focus" if focus else "", side="above")
    S.callout((21.2, 8.2, 3.2), 62, -26, "B", "Only allowed actions reach live tools", side="right")
    return S.figure(
        "An AI helper sends actions toward a hard permission lock wall that blocks unsafe calls and passes only allowed actions to live tools",
        "Illustrative", n=n,
        caption="A hard lock on the tool stops unsafe actions even when text prompts fail",
        labels_ok=LABELS_OK,
    )


def scope_gate_scene(n: int = 1, focus: bool = True) -> str:
    """Honest Scope & Disproof Gate: draft claims -> human check & disproof test (focus) -> approved record."""
    S = Scene(14, gp=False)
    S.slab(-1, -1, 27, 13, .5, grid=2)
    f = "focus" if focus else ""
    S.sub("drafts")
    for k in range(3):
        S.box(1.4, 2.2 + k * 2.8, .5, 3.8, 2.0, 1.4 + k * 0.5, key=10 + k)
    S.sub("human check")
    S.box(10.5, 2.6, .5, 3.4, 6.8, 3.6, cls=f, key=20)
    if focus:
        S.halo((12.2, 6.0, .5), 5.0, key=9)
    S.sub("approved")
    S.box(19.4, 3.2, .5, 4.6, 5.6, 2.4, key=30)
    S.line((5.4, 6.0, 1.8), (10.3, 6.0, 1.8), "ln", key=5)
    S.line((14.1, 6.0, 1.8), (19.2, 6.0, 1.8), "dash", key=5)
    S.callout((3.3, 6.0, 3.2), -36, -62, "A", "Pinned draft notes", side="above")
    S.callout((12.2, 6.0, 4.2), 18, -64, "1", "Human check & disproof test", state="focus" if focus else "", side="above")
    S.callout((21.7, 6.0, 3.0), 62, -26, "B", "Published only after sign-off", side="right")
    return S.figure(
        "Pinned draft notes enter a human check and disproof gate before any claim is approved for publishing",
        "Illustrative", n=n,
        caption="Every claim stays marked draft until a human checks the source and disproof test",
        labels_ok=LABELS_OK,
    )


# ---------------------------------------------------------------- what each deck uses

# deck code -> (illustration builder name, icon name)
DECK_ART = {
    "DECK-00": ("atlas_system", "atlas"),
    "DECK-01": ("reasoning", "check"),
    "DECK-02": ("memory", "memory"),
    "DECK-03": ("code_gate", "code"),
    "DECK-04": ("robot_arm", "arm"),
    "DECK-05": ("furnace", "furnace"),
    "DECK-06": ("studio", "studio"),
    "DECK-07": ("energy_sensing", "atlas"),
}

# where each illustration came from: reused (already house style), adapted (redrawn from older art), new
ART_SOURCES = {
    "atlas_system": ("reused", "scripts/house_figures.py: atlas_system_figure"),
    "studio": ("reused", "engine/house_pages.py: studio_figure"),
    "reasoning": ("adapted", "scripts/iso25d_illustrations.py: verifiable-reasoning-and-data-flywheels plate"),
    "memory": ("adapted", "scripts/iso25d_illustrations.py: memory-bandwidth-serving-and-hardware-codesign plate"),
    "code_gate": ("adapted", "scripts/iso25d_illustrations.py: ai-native-software-factories-and-vericoding plate"),
    "robot_arm": ("adapted", "scripts/iso25d_illustrations.py: world-models-and-embodied-physical-control plate"),
    "furnace": ("adapted", "scripts/iso25d_illustrations.py: geometry-invariants-and-scientific-discovery plate"),
    "energy_sensing": ("new", "scripts/deck_art.py: energy_sensing_scene (DECK-07 convergence)"),
}


def illustration(name: str, n: int = 1, focus: bool = True) -> str:
    """The illustration for a deck. The reused figures always draw their own one focus part."""
    if name == "atlas_system":
        from house_figures import atlas_system_figure
        return atlas_system_figure(n)
    if name == "studio":
        from house_pages import studio_figure
        return studio_figure(n)
    return {
        "reasoning": reasoning_scene,
        "memory": memory_scene,
        "code_gate": code_gate_scene,
        "robot_arm": robot_arm_scene,
        "furnace": furnace_scene,
        "energy_sensing": energy_sensing_scene,
        "tool_lock": tool_lock_scene,
        "scope_gate": scope_gate_scene,
    }[name](n, focus)


def deck_illustration(code: str, n: int = 1) -> str:
    name = DECK_ART.get(code, ("", ""))[0]
    return illustration(name, n) if name else ""


def deck_icon(code: str) -> str:
    name = DECK_ART.get(code, ("", ""))[1]
    return icon(name) if name else ""
