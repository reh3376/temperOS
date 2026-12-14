"""The Forge program icon (ART-6.6), approved by the owner on 2026-12-14 (candidate FG-01 of round 5).

An anvil in a fine outline with the accent trace of a process variable settling onto the anvil's mid-line after a
disturbance: the trace starts with its largest swing and dies away. No line is drawn for the axis. Anvil outline 0.3,
trace 0.7, first swing 5.0, on the 24-unit grid. svg(name, mode) is one icon.
"""

from __future__ import annotations

import math

from .icons import MODES

THIRD_PARTY: list = []
NAMES = ["forge"]
ANVIL = "M3 9 H21 V12 H15.5 C15 13.8 14.5 14.3 14.5 15.5 V17 H18 V20 H6 V17 H9.5 V15.5 C9.5 14.3 9 13.8 8.5 12 H6.5 C4.5 12 3 11 3 9 Z"


def _trace(x0: float, x1: float, yc: float, amp: float, w: float, k: float, color: str, sw: float) -> str:
    n = 90
    pts = []
    for i in range(n + 1):
        t = (x1 - x0) * i / n
        pts.append(f"{x0 + t:.2f} {yc - amp * math.exp(-k * t) * math.cos(w * t):.2f}")
    return f'<path d="M{" L".join(pts)}" fill="none" stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>'


def body(name: str, mode: str) -> str:
    m, a, _ = MODES[mode]
    anvil = f'<path d="{ANVIL}" fill="none" stroke="{m}" stroke-width="0.3" stroke-linecap="round" stroke-linejoin="round"/>'
    return anvil + _trace(3, 21, 14.5, 5.0, 0.82, 0.17, a, 0.7)


def svg(name: str = "forge", mode: str = "dark") -> str:
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" width="24" height="24">{body(name, mode)}</svg>'
