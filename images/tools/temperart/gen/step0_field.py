"""Step 0 test generator: a calm dark field with a soft vignette and fine grain.

It exists to prove the path from script to approved file. It is not temperOS art
and carries no palette decisions: the colours are placeholders chosen only so the
result is easy to look at. The real palette is chosen in Step 1 and Step 2.
"""

from __future__ import annotations

import numpy as np
from PIL import Image

TOP = np.array([0.10, 0.12, 0.15], dtype=np.float32)
BOTTOM = np.array([0.21, 0.24, 0.29], dtype=np.float32)


def draw(seed: int, width: int, height: int) -> Image.Image:
    rng = np.random.Generator(np.random.PCG64(seed))
    y = np.linspace(0.0, 1.0, height, dtype=np.float32)[:, None]
    x = np.linspace(0.0, 1.0, width, dtype=np.float32)[None, :]
    base = TOP + (BOTTOM - TOP) * y[..., None]                      # (h, 1, 3)
    radius = np.sqrt((x - 0.5) ** 2 + (y - 0.5) ** 2)                # (h, w)
    vignette = (1.0 - 0.45 * radius**2 / 0.5)[..., None]             # (h, w, 1)
    grain = rng.normal(0.0, 0.004, size=(height, width, 1)).astype(np.float32)
    pixels = np.clip(base * vignette + grain, 0.0, 1.0)
    return Image.fromarray((pixels * 255.0 + 0.5).astype(np.uint8), "RGB")
