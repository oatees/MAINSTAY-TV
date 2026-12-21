"""Resolve the Archivo font file used by the graphics scripts.

Priority:
1. $MAINSTAY_FONT - a variable TTF covering every weight.
2. /tmp/fonts/Archivo.ttf - the variable font older setups relied on.
3. The static Archivo-<weight>.ttf files checked into the repo.

Callers still try ``set_variation_by_axes`` on the result; that is a no-op for
the static fonts, so a missing variable font simply means the nearest static
weight is used.
"""
from __future__ import annotations

import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATIC_DIR = ROOT / "design" / "spotlights" / "ara-africa" / "assets" / "fonts"


def _static_weight(weight: int) -> int:
    """Map an arbitrary weight to the nearest static file that exists."""
    if weight >= 800:
        return 900
    if weight >= 600:
        return 700
    return 400


def font_path(weight: int = 900) -> Path:
    env = os.environ.get("MAINSTAY_FONT")
    if env:
        return Path(env)
    variable = Path("/tmp/fonts/Archivo.ttf")
    if variable.exists():
        return variable
    static = STATIC_DIR / f"Archivo-{_static_weight(weight)}.ttf"
    if static.exists():
        return static
    return STATIC_DIR / "Archivo-900.ttf"
