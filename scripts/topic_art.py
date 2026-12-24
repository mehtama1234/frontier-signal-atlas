#!/usr/bin/env python3
"""Hand-made house-style artwork for the topic decks (site/decks/topics), drawn at build time with the house kit's drawkit.

Each topic deck gets one illustration of the real thing the topic is about and one small icon. Same rules as
scripts/deck_art.py: house isometric line style, at most ONE rust part (the thing in focus), no numbers (so every
drawing is labelled Illustrative), labels are HTML callouts at 14px or more, CSS tokens only (dark mode follows).

Where the artwork came from (see TOPIC_SOURCES):
  reused   five presenter-deck drawings in scripts/deck_art.py, where the topic is the same thing, and the
           atlas drawing for the topic keynote
  adapted  the six fundamental-limit plates in scripts/iso25d_illustrations.py (render_limit_25d): the plate's layout
           and story kept (wide source and narrow channel, memory tower and bridge, late correction, data island and
           empty region, hard wall, proxy tower), redrawn as the topic's real parts in the house kit
  new      scenes for topics no older plate fits, and the topic icons
Standard library only.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for p in (str(ROOT / "site" / "house-kit"), str(ROOT / "scripts"), str(ROOT / "engine")):
    if p not in sys.path:
        sys.path.insert(0, p)

from drawkit.scene import Scene  # noqa: E402
from deck_art import LABELS_OK, illustration as deck_illustration_by_name, icon as deck_icon_by_name  # noqa: E402


def _b(S: Scene, x, y, z, w, d, h, cls="", k=0.0):
    """A box whose drawing order follows its place on the floor (front = larger x + y)."""
    S.box(x, y, z, w, d, h, cls=cls, key=x + w / 2 + y + d / 2 + z * .01 + k)


def _fig(S: Scene, n: int, title: str, caption: str) -> str:
    return S.figure(title, "Illustrative", n=n, caption=caption, labels_ok=LABELS_OK)


def _person(S: Scene, x, y, k=0.0):
    """A small token for a person or an agent: a short post with a ball on top."""
    S.cyl("z", (x, y), .55, .5, 2.1, key=x + y + k)
    S.ball((x, y, 2.7), .55, key=x + y + .01 + k)


# ---------------------------------------------------------------- adapted from the six limit plates


def market_scene(n=1, focus=True):
    """strategic_agents_and_market_mechanisms. Adapted from the incentive_or_proxy_gap plate (start, proxy tower, real goal):
    agents bid into an auction; the price rule is what they learn to play; the real value sits apart."""
    S = Scene(14, gp=False)
    S.slab(-1, -1, 26, 13, .5, grid=2)
    f = "focus" if focus else ""
    S.sub("agents")
    for i, y in enumerate((2, 5.5, 9)):
        _person(S, 2, y, k=i * .01)
        S.line((2.8, y, 1.4), (8.8, 5.5, 1.4), "dash", key=5)
    S.sub("auction")
    _b(S, 9, 3, .5, 5, 5, 1.2, f)
    _b(S, 10.2, 4.2, 1.7, 2.6, 2.6, 4, f, k=.1)
    if focus:
        S.halo((11.5, 5.5, .5), 4.2, key=-1)
    S.line((14.2, 5.5, 1.2), (17.8, 5.5, 1.2), "ln", key=5)
    S.sub("winners")
    for k in range(3):
        _b(S, 18, 3.5, .5 + k * .8, 4, 4, .8, k=k * .01)
    S.ghost(18, 9.2, .5, 4, 2.4, 1.6, key=40)
    S.callout((2, 2, 3.2), -30, -60, "A", "Bidding agents", side="above")
    S.callout((11.5, 5.5, 5.7), 20, -70, "1", "Auction price rule", state="focus" if focus else "", side="above")
    S.callout((20, 5.5, 2.9), 70, -30, "B", "Who won and what they paid", side="right")
    S.callout((20, 10.4, 2.1), 40, 60, "C", "Buyers' real value", "Not seen by the rule", state="notrun", side="below", phone=False)
    return _fig(S, n, "Three agents send bids to an auction block with a tall price rule; winners stack up after it; "
                      "the buyers' real value is a dashed outline the rule never sees",
                "Agents learn to play the price rule, not the buyers' real value")


def physics_check_scene(n=1, focus=True):
    """world_model_evaluation_and_economics. Adapted from the incentive_or_proxy_gap plate: a screen that looks right
    (the proxy) beside a physics check of where a rolling ball really goes."""
    S = Scene(14, gp=False)
    S.slab(-1, -1, 26, 13, .5, grid=2)
    f = "focus" if focus else ""
    S.sub("screen")
    _b(S, 1, 1, .5, 1, 6, 5)
    S.flat([(2.001, 1.6, 1.4), (2.001, 6.4, 1.4), (2.001, 6.4, 5), (2.001, 1.6, 5)], "fd", key=4.6)
    S.sub("ramp")
    S.extrude([(5, .5), (13, .5), (5, 4.5)], "y", 7, 10, key=12)
    S.ball((6, 8.5, 4.4), .8, key=13)
    S.path([(7, 8.5, 3.8), (12, 8.5, 1.1), (19, 8.5, 1.1)], "ln", key=14)
    S.path([(7, 8.5, 3.8), (12, 8.5, 1.6), (17, 8.5, 2.6)], "dash", key=14)
    S.sub("physics check")
    _b(S, 19, 6.5, .5, 4, 4, 3, f)
    if focus:
        S.halo((21, 8.5, .5), 3.4, key=-1)
    S.callout((1.5, 4, 5.5), -20, -60, "A", "Video that looks right", side="above")
    S.callout((17, 8.5, 2.6), -10, -80, "B", "Predicted path (dashed) against the real one", side="above", phone=False)
    S.callout((21, 8.5, 3.5), 70, 30, "1", "Physics check", state="focus" if focus else "", side="right")
    return _fig(S, n, "A screen shows a video that looks right; a ball rolls down a ramp, its predicted path rises away "
                      "from the real path; a physics check box at the end compares them",
                "A world model is judged by where the ball really goes, not by how real the video looks")


def drive_sim_scene(n=1, focus=True):
    """world_models_industrial_verticals. Adapted from the sample_support plate (data island, empty region):
    recorded drives build a simulator; roads never driven stay outside what it knows."""
    S = Scene(14, gp=False)
    S.slab(-1, -1, 27, 13, .5, grid=2)
    f = "focus" if focus else ""
    S.sub("road")
    S.flat([(0, 1, .51), (25, 1, .51), (25, 4.4, .51), (0, 4.4, .51)], "tex", key=0)
    for x in range(1, 24, 3):
        S.line((x, 2.7, .52), (x + 1.4, 2.7, .52), "ln", key=.1)
    _b(S, 3, 1.4, .5, 3.4, 1.8, 1.2, k=1)
    _b(S, 3.7, 1.6, 1.7, 1.8, 1.4, .7, k=1.01)
    S.sub("drive logs")
    for k in range(3):
        _b(S, 1, 7.5, .5 + k * .6, 4, 3, .6, k=k * .01)
    S.line((5.2, 9, .9), (9.8, 8.6, .9), "dash", key=8)
    S.sub("simulator")
    _b(S, 10, 6.6, .5, 5, 4, 3.4, f)
    S.flat([(10.001, 7.4, 1.6), (10.001, 9.8, 1.6), (10.001, 9.8, 3.4), (10.001, 7.4, 3.4)], "fd", key=19)
    if focus:
        S.halo((12.5, 8.6, .5), 3.8, key=-1)
    S.ghost(18, 6, .5, 6, 5, 1.4, key=40)
    S.callout((3, 9, 2.3), -30, 60, "A", "Recorded drives", side="below")
    S.callout((4.7, 2.3, 2.4), -20, -60, "B", "Car on the road", side="above", phone=False)
    S.callout((12.5, 8.6, 3.9), 20, 90, "1", "Simulator built from them", state="focus" if focus else "", side="below")
    S.callout((23, 9, 1.9), 60, 50, "C", "Roads never recorded", "Not covered", state="notrun", side="below", phone=False)
    return _fig(S, n, "A car on a road; stacked drive recordings feed a simulator box; a dashed outline marks roads "
                      "that were never recorded",
                "A driving simulator is only as good as the roads it has seen")


def gpu_racks_scene(n=1, focus=True):
    """ai_infrastructure_training_and_serving. Adapted from the waiting_or_movement plate (memory tower, narrow bridge,
    waiting cores): two GPU racks joined by one network link; the GPUs wait on it."""
    S = Scene(14, gp=False)
    S.slab(-1, -1, 27, 14, .5, grid=2)
    f = "focus" if focus else ""
    for r, x0 in enumerate((1, 17)):
        S.sub(f"rack {r + 1}")
        for i in range(3):
            _b(S, x0 + i * 2.4, 2, .5, 2, 7, 6, k=r)
            for j in range(5):
                S.line((x0 + i * 2.4 + 2.001, 2.6, 1.4 + j), (x0 + i * 2.4 + 2.001, 8.4, 1.4 + j), "lq", key=x0 + i * 2.4 + 7.6 + r)
    S.sub("network link")
    _b(S, 10.5, 9.2, .5, 3.6, 2.6, 1.6, f, k=20)
    if focus:
        S.halo((12.3, 10.5, .5), 3, key=-1)
    S.path([(7, 9.1, 1.2), (7, 10.5, 1.2), (10.4, 10.5, 1.2)], "ln", key=30)
    S.path([(14.2, 10.5, 1.2), (18, 10.5, 1.2), (18, 9.1, 1.2)], "ln", key=40)
    S.callout((4, 5.5, 6.5), -40, -60, "A", "GPU racks", side="above")
    S.callout((12.3, 10.5, 2.1), 0, 70, "1", "Network link between racks", state="focus" if focus else "", side="below")
    S.callout((20, 5.5, 6.5), 60, -60, "B", "GPUs that wait for the next batch", side="right")
    return _fig(S, n, "Two racks of GPU servers joined through one network box; the GPUs wait while data crosses it",
                "Training and serving slow down while data crosses between racks")


def quorum_scene(n=1, focus=True):
    """distributed_consensus_parallel_silicon_and_production_ai. Adapted from the waiting_or_movement plate:
    five servers round one shared log; each write waits until a majority has it."""
    S = Scene(14, gp=False)
    S.slab(-2, -2, 27, 18, .5, grid=2)
    f = "focus" if focus else ""
    cx, cy = 11.5, 7
    for i in range(5):
        a = math.pi / 2 + i * 2 * math.pi / 5
        x, y = cx + 10 * math.cos(a), cy + 7 * math.sin(a)
        S.sub(f"server {i + 1}")
        _b(S, x - 1, y - 1, .5, 2, 2, 2.6)
        S.line((x, y, 1.2), (cx, cy, 1.2), "dash" if i == 4 else "ln", key=min(x + y, cx + cy) - .5)
    S.sub("shared log")
    for k in range(4):
        _b(S, cx - 1.8, cy - 1.8, .5 + k * .55, 3.6, 3.6, .55, f, k=k * .01)
    if focus:
        S.halo((cx, cy, .5), 3, key=-1)
    S.callout((cx, cy, 2.7), 10, -90, "1", "Shared log", "Kept when most servers agree", state="focus" if focus else "", side="above")
    S.callout((cx, cy + 7, 3.1), 40, 50, "A", "Servers", side="below")
    a4 = math.pi / 2 + 4 * 2 * math.pi / 5
    S.callout((cx + 10 * math.cos(a4), cy + 7 * math.sin(a4), 3.1), 60, -40, "B", "A slow server", "Not waited for", side="right", phone=False)
    return _fig(S, n, "Five servers in a ring around a stacked shared log; four are linked by solid lines, one slow server by a dashed line",
                "A write counts once most servers hold it, so one slow server does not stop the rest")


def release_scene(n=1, focus=True):
    """autonomous_software_factories_and_ops. Adapted from the feedback_or_delay plate (rising steps, late correction):
    agent changes go out in growing steps; a monitor sees trouble late; the rollback path runs back."""
    S = Scene(14, gp=False)
    S.slab(-1, -1, 27, 12, .5, grid=2)
    f = "focus" if focus else ""
    S.sub("agents")
    _person(S, 2, 3)
    _person(S, 2, 7)
    S.sub("release steps")
    for i, h in enumerate((1, 2, 3.2)):
        _b(S, 6 + i * 4, 3, .5, 3.4, 4, h, k=i * .01)
        S.line((6 + i * 4 - .6, 5, .9), (6 + i * 4, 5, .9), "ln", key=6 + i * 4)
    S.sub("monitor")
    S.cyl("z", (20, 5), .25, .5, 4.5, cls=f, key=24)
    _b(S, 19, 3.5, 4.5, 1, 3, 2.2, f, k=.2)
    if focus:
        S.halo((20, 5, .5), 2.4, key=-1)
    S.path([(19, 9, .6), (12, 10, .6), (5, 9.5, .6)], "dash", key=30)
    S.callout((2, 5, 2.7), -30, -60, "A", "Coding agents", side="above")
    S.callout((14, 5, 3.7), -10, -80, "B", "Release to more users at each step", side="above", phone=False)
    S.callout((20, 5, 6.7), 70, -20, "1", "Monitor that sees errors late", state="focus" if focus else "", side="right")
    S.callout((12, 10, .6), 0, 60, "C", "Roll back", side="below")
    return _fig(S, n, "Coding agents send a change out in three growing steps; a monitor on a post at the end sees errors "
                      "late; a dashed path runs back to roll the change back",
                "The later the monitor sees an error, the more users the change has reached")


def equation_scene(n=1, focus=True):
    """scientific_discovery_and_structure_recovery. Adapted from the information plate (wide source, narrow channel,
    small model): many measured points go through a short rule; the rule predicts a new case."""
    S = Scene(14, gp=False)
    S.slab(-1, -1, 27, 13, .5, grid=2)
    f = "focus" if focus else ""
    S.sub("measurements")
    _b(S, 0, 1, .5, 7, 9, .5)
    for a in range(4):
        for b in range(5):
            S.ball((1 + a * 1.7, 2 + b * 1.8, 1.5 + .25 * math.sin(a + b * 1.3)), .35, key=1 + a * 1.7 + 2 + b * 1.8)
    S.line((7.2, 5.5, 1.4), (10.8, 5.5, 1.4), "ln", key=9)
    S.sub("short rule")
    _b(S, 11, 4, .5, 3.6, 3, 2.2, f)
    for j in range(2):
        S.line((11.4, 4.6 + j * 1.2, 2.71), (14.2 - j * 1.2, 4.6 + j * 1.2, 2.71), "ln", key=17)
    if focus:
        S.halo((12.8, 5.5, .5), 3, key=-1)
    S.line((14.8, 5.5, 1.4), (18.8, 5.5, 1.4), "ln", key=17)
    S.sub("new case")
    _b(S, 19, 4, .5, 3, 3, 1.6)
    S.ball((20.5, 5.5, 2.6), .5, key=26)
    S.callout((3.5, 5.5, 2), -30, 70, "A", "Measured data points", side="below")
    S.callout((12.8, 5.5, 2.8), 0, -80, "1", "Short rule found from them", state="focus" if focus else "", side="above")
    S.callout((20.5, 5.5, 3), 60, -40, "B", "A new case the rule predicts", side="right")
    return _fig(S, n, "A tray of measured points feeds a small block carrying two short lines, a rule; the rule then predicts a new point",
                "A short rule that fits the data is checked on a case it has not seen")


def channel_scene(n=1, focus=True):
    """information_limits_convexity_and_causal_rigor. Adapted from the information plate: a detailed source, a narrow
    channel that caps what crosses, and the copy rebuilt at the far end."""
    S = Scene(14, gp=False)
    S.slab(-1, -1, 27, 12, .5, grid=2)
    f = "focus" if focus else ""
    S.sub("source")
    _b(S, 1, 1.5, .5, 5, 7, 4.6)
    for j in range(5):
        S.line((6.001, 2.2, 1.3 + j * .8), (6.001, 7.8, 1.3 + j * .8), "lq", key=10)
    S.sub("channel")
    S.prism((6.2, 5, 2.4), (14, 5, 2.4), {"w": .9, "h": .9}, cls=f, key=11)
    if focus:
        S.halo((10, 5, .5), 2.4, key=-1)
    S.sub("copy")
    _b(S, 14.4, 3, .5, 4, 4, 3)
    for j in range(2):
        S.line((18.401, 3.6, 1.6 + j * 1.2), (18.401, 6.4, 1.6 + j * 1.2), "lq", key=24)
    S.ghost(14.4, 8.2, .5, 4, 2, 1.4, key=30)
    S.callout((3.5, 5, 5.1), -30, -60, "A", "Source with much detail", side="above")
    S.callout((10, 5, 2.9), 0, -80, "1", "Narrow channel", state="focus" if focus else "", side="above")
    S.callout((16.4, 5, 3.5), 70, -30, "B", "Copy rebuilt at the far end", side="right")
    S.callout((16.4, 9.2, 1.9), 40, 60, "C", "Detail that did not cross", "Lost for good", state="notrun", side="below", phone=False)
    return _fig(S, n, "A tall source block with many lines sends data through a thin channel to a smaller copy; "
                      "a dashed outline beside the copy marks the detail that did not cross",
                "No later step can bring back detail the channel dropped")


def sandbox_scene(n=1, focus=True):
    """end_to_end_ai_agents_systems_safety_and_trust. Adapted from the boundary_constraint plate (safe region, hard wall,
    forbidden zone): an agent works with its tools inside a walled sandbox; keys and live systems stay outside."""
    S = Scene(14, gp=False)
    S.slab(-1, -1, 27, 13, .5, grid=2)
    f = "focus" if focus else ""
    S.sub("sandbox wall")
    _b(S, 1, 1, .5, 13, .5, 2.4, f)
    _b(S, 1, 1, .5, .5, 10, 2.4, f, k=.01)
    _b(S, 1, 10.5, .5, 13, .5, 1, f, k=30)
    _b(S, 13.5, 1, .5, .5, 10, 1, f, k=30)
    if focus:
        S.halo((7.5, 6, .5), 7.4, key=-1)
    S.sub("agent and tools")
    _person(S, 5, 6)
    _b(S, 8, 3, .5, 2, 2, 1.2)
    _b(S, 8, 7, .5, 2, 2, 1.8)
    S.line((5.6, 6, 1.4), (7.9, 4, 1), "ln", key=12)
    S.line((5.6, 6, 1.4), (7.9, 8, 1), "ln", key=12)
    S.sub("outside")
    _b(S, 18, 2, .5, 4, 3, 2.6)
    _b(S, 18, 7, .5, 4, 3, 1.4)
    S.line((14.2, 6, 1), (17.8, 8, 1), "dash", key=26)
    S.callout((5, 6, 3.3), -40, -60, "A", "Agent and its tools", side="above")
    S.callout((14, 3, 1.5), 40, -90, "1", "Sandbox wall", state="focus" if focus else "", side="above")
    S.callout((22, 8.5, 1.9), 40, 60, "B", "Keys and live systems", "Outside the wall", side="below")
    return _fig(S, n, "An agent token and two tool blocks inside a low walled square; outside it, two blocks for keys and "
                      "live systems; a dashed line marks the one request that must cross the wall",
                "The agent works inside a wall; its keys and the live systems stay outside")


# ---------------------------------------------------------------- new scenes


def cascade_scene(n=1, focus=True):
    """collective_dynamics_and_phase_transitions. Many agents copy their neighbours; past a threshold a group tips together."""
    S = Scene(14, gp=False)
    S.slab(-1, -1, 26, 13, .5, grid=2)
    f = "focus" if focus else ""
    tipped = {(4, 1), (4, 2), (5, 1), (5, 2), (5, 3), (4, 3)}
    for a in range(6):
        for b in range(4):
            x, y = 1.5 + a * 4, 1.5 + b * 3
            if (a, b) in tipped:
                continue
            S.sub(f"agent {a}-{b}")
            S.cyl("z", (x, y), .6, .5, 1.6, key=x + y)
    S.sub("cascade")
    for (a, b) in sorted(tipped):
        x, y = 1.5 + a * 4, 1.5 + b * 3
        S.cyl("z", (x, y), .6, .5, 4, cls=f, key=x + y + .01)
    if focus:
        S.halo((19.5 + 2, 7.5, .5), 4.6, key=-1)
    S.callout((5.5, 4.5, 1.6), -30, 70, "A", "Agents that copy their neighbours", side="below")
    S.callout((21.5, 7.5, 4), 40, -90, "1", "A group tips at once", state="focus" if focus else "", side="above")
    return _fig(S, n, "A grid of short posts, one per agent; in one corner six posts stand tall together, a group that tipped at once",
                "Small copying between neighbours can tip a whole group past a threshold")


def flywheel_scene(n=1, focus=True):
    """data_flywheels_continual_learning_and_memory. A model answers users; the logs pass a filter; what passes trains the next model."""
    S = Scene(14, gp=False)
    S.slab(-1, -1, 26, 14, .5, grid=2)
    f = "focus" if focus else ""
    S.sub("model")
    _b(S, 1, 4, .5, 4, 4, 3.4)
    S.sub("users")
    for i, y in enumerate((1.5, 5, 8.5)):
        _person(S, 10, y, k=i * .01)
    S.line((5.2, 6, 1.6), (9.2, 5, 1.6), "ln", key=11)
    S.sub("logs")
    for k in range(3):
        _b(S, 13, 4, .5 + k * .6, 3.4, 4, .6, k=k * .01)
    S.line((10.8, 5, 1.2), (12.8, 6, 1.2), "ln", key=16)
    S.sub("filter")
    _b(S, 19, 3.5, .5, 4, 5, 2.4, f)
    for j in range(3):
        S.line((19.4, 4.3 + j * 1.6, 2.91), (22.6, 4.3 + j * 1.6, 2.91), "ln", key=24)
    if focus:
        S.halo((21, 6, .5), 3.8, key=-1)
    S.line((16.6, 6, 1.2), (18.8, 6, 1.2), "ln", key=19)
    S.path([(21, 10.2, .6), (12, 12, .6), (3, 10.2, .6), (3, 8.2, .6)], "dash", key=40)
    S.callout((3, 6, 3.9), -40, -40, "A", "Model", side="left")
    S.callout((10, 1.5, 3.3), 30, -70, "B", "People who use it", side="above", phone=False)
    S.callout((21, 6, 2.9), 70, -30, "1", "Filter on what gets kept", state="focus" if focus else "", side="right")
    S.callout((12, 12, .6), 0, 50, "C", "Kept data trains the next model", side="below")
    return _fig(S, n, "A model block, three people, a stack of logs, and a filter box; a dashed loop runs from the filter back to the model",
                "What the filter keeps decides what the next model learns")


def ratings_scene(n=1, focus=True):
    """preference_alignment_interpretability_and_safety. People rate answers; one rule combines the ratings; the model is
    trained on the result, and the ratings are not the same as what people meant."""
    S = Scene(14, gp=False)
    S.slab(-1, -1, 26, 13, .5, grid=2)
    f = "focus" if focus else ""
    S.sub("people")
    for i, y in enumerate((1.5, 4.5, 7.5, 10.5)):
        _person(S, 2, y, k=i * .01)
        S.line((2.8, y, 1.4), (8.8, 6, 1.4), "dash", key=5)
    S.sub("combine")
    _b(S, 9, 4, .5, 4, 4, 2.8, f)
    if focus:
        S.halo((11, 6, .5), 3.4, key=-1)
    S.line((13.2, 6, 1.4), (16.8, 6, 1.4), "ln", key=14)
    S.sub("model")
    _b(S, 17, 3.5, .5, 5, 5, 3.6)
    S.callout((2, 6, 3.2), -40, -80, "A", "People rating answers", side="above")
    S.callout((11, 6, 3.3), 10, -80, "1", "Rule that combines the ratings", state="focus" if focus else "", side="above")
    S.callout((19.5, 6, 4.1), 70, -30, "B", "Model trained on the result", side="right")
    return _fig(S, n, "Four people send ratings to one block that combines them; a larger model block is trained on what comes out",
                "One rule turns many people's ratings into one training signal")


def flow_grip_scene(n=1, focus=True):
    """generative_flows_sdes_and_embodied_manipulation. Random start points travel straight paths to a finished shape;
    a gripper holds a part with soft force."""
    S = Scene(14, gp=False)
    S.slab(-1, -1, 27, 13, .5, grid=2)
    f = "focus" if focus else ""
    S.sub("start points")
    pts = [(1.5, 2), (3.4, 4.6), (1.2, 7), (3.8, 9.4), (2.2, 10.8), (4.4, 1.4)]
    ends = [(9.5, 4), (10.5, 5), (9.5, 6), (10.5, 7), (9.5, 8), (10.5, 3)]
    for (x, y), (ex, ey) in zip(pts, ends):
        S.ball((x, y, 1.2), .35, key=x + y)
        S.line((x + .4, y, 1.2), (ex, ey, 1.2), "dash", key=x + y + .5)
    S.sub("finished shape")
    _b(S, 9, 2.5, .5, 2.2, 6.5, 1.8)
    S.sub("gripper")
    S.cyl("z", (18, 6), .5, 5, 8.5, cls=f, key=30)
    _b(S, 16.8, 5.4, 4, 2.4, 1.2, 1, f, k=.1)
    _b(S, 16.8, 4.2, 1.6, .5, 1, 2.4, f, k=.2)
    _b(S, 18.7, 6.8, 1.6, .5, 1, 2.4, f, k=.3)
    if focus:
        S.halo((18, 6, .5), 3, key=-1)
    _b(S, 17.3, 5.2, .5, 1.4, 1.6, 2)
    S.callout((2, 7, 1.6), -30, 70, "A", "Random starting points", side="below")
    S.callout((10, 5.75, 2.3), 0, -90, "B", "Straight paths to a finished shape", side="above", phone=False)
    S.callout((18, 6, 8.5), 60, -30, "1", "Gripper that holds with soft force", state="focus" if focus else "", side="right")
    return _fig(S, n, "Scattered points travel straight dashed paths to a finished block; beside it a two-finger gripper holds a small part",
                "Straight paths make a shape in few steps; a soft grip handles contact")


def sequence_state_scene(n=1, focus=True):
    """representation_geometry_and_efficient_models. A long input goes past a small kept state instead of a growing store;
    the output reads the state."""
    S = Scene(14, gp=False)
    S.slab(-1, -1, 28, 12, .5, grid=2)
    f = "focus" if focus else ""
    S.sub("long input")
    for i in range(9):
        _b(S, 1 + i * 1.5, 1.5, .5, 1.1, 1.6, 1.1, k=i * .001)
    S.line((7, 3.4, .9), (11, 5.8, .9), "ln", key=7)
    S.sub("kept state")
    _b(S, 11, 5, .5, 3.4, 3.4, 2.6, f)
    if focus:
        S.halo((12.7, 6.7, .5), 3, key=-1)
    S.line((14.6, 6.7, 1.4), (18.6, 6.7, 1.4), "ln", key=17)
    S.sub("output")
    _b(S, 19, 5.5, .5, 3, 2.4, 1.6)
    S.ghost(4, 6, .5, 4, 4, 3.6, key=10)
    S.callout((7, 2.3, 1.6), 20, -70, "A", "Long input, one piece at a time", side="above")
    S.callout((12.7, 6.7, 3.1), 30, 80, "1", "Small kept state", state="focus" if focus else "", side="below")
    S.callout((20.5, 6.7, 2.1), 60, -40, "B", "Answer read from the state", side="right")
    S.callout((6, 8, 4.1), -40, -60, "C", "Store that grows with the input", "Not used", state="notrun", side="above", phone=False)
    return _fig(S, n, "A row of input pieces feeds one small block that stays the same size; a dashed outline shows the "
                      "growing store it replaces; the answer is read from the small block",
                "A small state of fixed size replaces a store that grows with the input")


def fusion_scene(n=1, focus=True):
    """multimodal_grounding_fusion_and_new_senses. A camera, a microphone and a touch pad feed one fusion block."""
    S = Scene(14, gp=False)
    S.slab(-1, -1, 26, 13, .5, grid=2)
    f = "focus" if focus else ""
    S.sub("camera")
    _b(S, 1, 1, .5, 2.6, 2.6, 2)
    S.cyl("x", (2.3, 1.5), .7, 3.6, 4.6, key=6)
    S.sub("microphone")
    S.cyl("z", (2.3, 6), .4, .5, 2.4, key=8.3)
    S.ball((2.3, 6, 3), .8, key=8.4)
    S.sub("touch pad")
    _b(S, 1, 9, .5, 3, 2.4, .4)
    for y in (2.3, 6, 10.2):
        S.line((4.8, y, 1.4), (10.8, 6, 1.4), "ln", key=5 + y)
    S.sub("fusion")
    _b(S, 11, 4, .5, 4, 4, 3, f)
    if focus:
        S.halo((13, 6, .5), 3.4, key=-1)
    S.line((15.2, 6, 1.4), (18.8, 6, 1.4), "ln", key=21)
    _b(S, 19, 4.8, .5, 3, 2.4, 1.2)
    S.callout((2.3, 2.3, 4), -30, -60, "A", "Camera, microphone, touch", side="above")
    S.callout((13, 6, 3.5), 0, -90, "1", "One model that joins the senses", state="focus" if focus else "", side="above")
    S.callout((20.5, 6, 1.7), 60, 40, "B", "One grounded answer", side="right")
    return _fig(S, n, "A camera, a microphone and a flat touch pad send lines into one block that joins them; a small answer block follows",
                "Signals from different senses meet in one model")


# ---------------------------------------------------------------- icons (new)


def topic_icon(name: str) -> str:
    """A small icon: ink only, no rust, no text."""
    if name in ("atlas", "check", "memory", "code", "arm", "furnace"):
        return deck_icon_by_name(name)
    S = Scene(3.2, gp=False)
    S.box(0, 0, 0, 10, 10, .6, key=0)
    if name == "market":
        _person(S, 2, 2); _person(S, 2, 7)
        S.box(5, 3, .6, 4, 4, 1, key=12); S.box(6, 4, 1.6, 2, 2, 3.4, key=13)
    elif name == "ball":
        S.extrude([(1, .6), (7, .6), (1, 4.6)], "y", 3, 6, key=6); S.ball((2, 4.5, 5.2), .9, key=9)
    elif name == "car":
        S.box(1, 3, .6, 7, 4, 1.4, key=8); S.box(2.5, 3.5, 2, 3.5, 3, 1.2, key=9)
    elif name == "racks":
        for i in range(3):
            S.box(1 + i * 2.8, 2, .6, 2.2, 6, 6, key=4 + i)
    elif name == "quorum":
        for i in range(5):
            a = math.pi / 2 + i * 2 * math.pi / 5
            S.box(5 + 3.5 * math.cos(a) - .8, 5 + 3.5 * math.sin(a) - .8, .6, 1.6, 1.6, 1.8, key=10 + math.sin(a))
        S.box(4, 4, .6, 2, 2, 2.6, key=10)
    elif name == "steps":
        for i, h in enumerate((1.2, 2.6, 4)):
            S.box(1 + i * 2.9, 3, .6, 2.4, 4, h, key=4 + i)
    elif name == "rule":
        S.box(2, 2.5, .6, 6, 5, 2.6, key=5)
        for j in range(2):
            S.line((2.6, 3.5 + j * 2, 3.21), (7.4 - j * 2, 3.5 + j * 2, 3.21), "ln", key=6)
    elif name == "channel":
        S.box(.8, 2, .6, 2.6, 6, 4.4, key=4); S.prism((3.4, 5, 2.4), (7, 5, 2.4), {"w": .8, "h": .8}, key=5)
        S.box(7, 3.5, .6, 2.2, 3, 2.4, key=8)
    elif name == "sandbox":
        S.box(1, 1, .6, 8, .6, 2, key=2); S.box(1, 1, .6, .6, 8, 2, key=2.1)
        S.box(1, 8.4, .6, 8, .6, 2, key=12); S.box(8.4, 1, .6, .6, 8, 2, key=12.1)
        _person(S, 5, 5)
    elif name == "cascade":
        for a in range(3):
            for b in range(3):
                S.cyl("z", (2 + a * 3, 2 + b * 3), .7, .6, 4.4 if a == 2 and b > 0 else 1.6, key=a + b)
    elif name == "flywheel":
        S.box(1, 3, .6, 3, 4, 2.6, key=5); S.box(6, 3, .6, 3, 4, 1.6, key=9)
        S.path([(7.5, 8, .7), (5, 9.4, .7), (2.5, 8, .7)], "ln", key=12)
    elif name == "ratings":
        for i, y in enumerate((1.5, 5, 8.5)):
            _person(S, 1.6, y, k=i * .01)
        S.box(5.5, 3, .6, 3.5, 4, 2.6, key=12)
    elif name == "grip":
        S.cyl("z", (5, 5), .5, 5, 8.5, key=10); S.box(3.8, 4.4, 4, 2.4, 1.2, 1, key=10.1)
        S.box(3.8, 3.4, 1.6, .5, 1, 2.4, key=10.2); S.box(5.7, 5.6, 1.6, .5, 1, 2.4, key=10.3)
    elif name == "state":
        for i in range(4):
            S.box(.6 + i * 1.6, 1, .6, 1.1, 1.4, 1.1, key=1 + i)
        S.box(5, 5, .6, 3.4, 3.4, 2.6, key=12)
    elif name == "fusion":
        S.cyl("z", (2, 2), .6, .6, 2.6, key=3); S.ball((2, 7.5, 2), .9, key=9)
        S.box(5, 3.5, .6, 4, 3, 3, key=10)
    else:
        raise KeyError(name)
    return S.svg(TOPIC_ICON_TITLES.get(name, name), cls="dk dv-icon", pad=2)


TOPIC_ICON_TITLES = {
    "market": "Icon: agents beside an auction block", "ball": "Icon: a ball on a ramp", "car": "Icon: a car",
    "racks": "Icon: GPU racks", "quorum": "Icon: five servers round a shared log", "steps": "Icon: three rising steps",
    "rule": "Icon: a block with a short rule", "channel": "Icon: a source, a narrow channel and a copy",
    "sandbox": "Icon: an agent inside a wall", "cascade": "Icon: posts with a tall group",
    "flywheel": "Icon: a model, its data and a loop", "ratings": "Icon: people beside a combining block",
    "grip": "Icon: a two-finger gripper", "state": "Icon: input pieces and a small kept state",
    "fusion": "Icon: senses feeding one block",
}

# ---------------------------------------------------------------- what each topic deck uses

SCENES = {
    "market": market_scene, "physics_check": physics_check_scene, "drive_sim": drive_sim_scene,
    "gpu_racks": gpu_racks_scene, "quorum": quorum_scene, "release": release_scene, "equation": equation_scene,
    "channel": channel_scene, "sandbox": sandbox_scene, "cascade": cascade_scene, "flywheel": flywheel_scene,
    "ratings": ratings_scene, "flow_grip": flow_grip_scene, "sequence_state": sequence_state_scene, "fusion": fusion_scene,
}

# topic id (frontier-landscape.json; "keynote" for the topic keynote) -> (illustration, icon)
TOPIC_ART = {
    "keynote": ("atlas_system", "atlas"),
    "test_time_compute_and_self_improvement": ("reasoning", "check"),
    "strategic_agents_and_market_mechanisms": ("market", "market"),
    "physical_ai_control_and_world_models": ("robot_arm", "arm"),
    "representation_geometry_and_efficient_models": ("sequence_state", "state"),
    "collective_dynamics_and_phase_transitions": ("cascade", "cascade"),
    "scientific_discovery_and_structure_recovery": ("equation", "rule"),
    "ai_native_software_engineering": ("code_gate", "code"),
    "efficient_ai_systems_and_hardware_codesign": ("memory", "memory"),
    "world_models_industrial_verticals": ("drive_sim", "car"),
    "world_model_evaluation_and_economics": ("physics_check", "ball"),
    "end_to_end_ai_agents_systems_safety_and_trust": ("sandbox", "sandbox"),
    "autonomous_software_factories_and_ops": ("release", "steps"),
    "ai_infrastructure_training_and_serving": ("gpu_racks", "racks"),
    "ai_for_science_bio_and_materials": ("furnace", "furnace"),
    "data_flywheels_continual_learning_and_memory": ("flywheel", "flywheel"),
    "preference_alignment_interpretability_and_safety": ("ratings", "ratings"),
    "generative_flows_sdes_and_embodied_manipulation": ("flow_grip", "grip"),
    "information_limits_convexity_and_causal_rigor": ("channel", "channel"),
    "distributed_consensus_parallel_silicon_and_production_ai": ("quorum", "quorum"),
    "multimodal_grounding_fusion_and_new_senses": ("fusion", "fusion"),
}

_PLATE = "scripts/iso25d_illustrations.py: render_limit_25d('{}') plate"
TOPIC_SOURCES = {
    "atlas_system": ("reused", "scripts/house_figures.py: atlas_system_figure (also the presenter keynote)"),
    "reasoning": ("reused", "scripts/deck_art.py: reasoning_scene (DECK-01)"),
    "robot_arm": ("reused", "scripts/deck_art.py: robot_arm_scene (DECK-04)"),
    "code_gate": ("reused", "scripts/deck_art.py: code_gate_scene (DECK-03)"),
    "memory": ("reused", "scripts/deck_art.py: memory_scene (DECK-02)"),
    "furnace": ("reused", "scripts/deck_art.py: furnace_scene (DECK-05)"),
    "market": ("adapted", _PLATE.format("incentive_or_proxy_gap")),
    "physics_check": ("adapted", _PLATE.format("incentive_or_proxy_gap")),
    "drive_sim": ("adapted", _PLATE.format("sample_support")),
    "gpu_racks": ("adapted", _PLATE.format("waiting_or_movement")),
    "quorum": ("adapted", _PLATE.format("waiting_or_movement")),
    "release": ("adapted", _PLATE.format("feedback_or_delay")),
    "equation": ("adapted", _PLATE.format("information")),
    "channel": ("adapted", _PLATE.format("information")),
    "sandbox": ("adapted", _PLATE.format("boundary_constraint")),
    "cascade": ("new", "scripts/topic_art.py"),
    "flywheel": ("new", "scripts/topic_art.py"),
    "ratings": ("new", "scripts/topic_art.py"),
    "flow_grip": ("new", "scripts/topic_art.py"),
    "sequence_state": ("new", "scripts/topic_art.py"),
    "fusion": ("new", "scripts/topic_art.py"),
}


def topic_illustration(topic_id: str, n: int = 1) -> str:
    name = TOPIC_ART.get(topic_id, ("", ""))[0]
    if not name:
        return ""
    return SCENES[name](n) if name in SCENES else deck_illustration_by_name(name, n)


def topic_icon_for(topic_id: str) -> str:
    name = TOPIC_ART.get(topic_id, ("", ""))[1]
    return topic_icon(name) if name else ""


if __name__ == "__main__":
    for tid in TOPIC_ART:
        assert topic_illustration(tid) and topic_icon_for(tid), tid
    print(f"topic_art: {len(TOPIC_ART)} topic decks, {len(SCENES)} topic scenes, {len(TOPIC_ICON_TITLES)} new icons")
