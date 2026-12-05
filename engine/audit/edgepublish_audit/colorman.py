"""
Colour management: sRGB design targets -> FOGRA39 CMYK under a TAC limit.

A saturated design colour can convert well past the press limit (a deep green
measured 283% here), so any colour over TAC_MAX is replaced by the nearest
in-gamut CMYK point in Lab, and the substitution cost is reported as dE.

If no FOGRA39 profile is installed, available() is False and the caller must
report that as a failed check - never as a skipped one.

Author: Roger Kim / Copyright (c) 2026 Roger Kim & EdgeChipLab
"""
import os

import numpy as np
from PIL import Image, ImageCms

TAC_MAX = 240.0

PROFILE_CANDIDATES = (
    os.environ.get("EDGEPUBLISH_CMYK_ICC", ""),
    "/usr/share/texlive/texmf-dist/tex/generic/colorprofiles/FOGRA39L_coated.icc",
    "/usr/share/color/icc/FOGRA39L_coated.icc",
    "/usr/share/color/icc/colord/FOGRA39L_coated.icc",
    "C:/Windows/System32/spool/drivers/color/FOGRA39L_coated.icc",
)

_state = {"profile": None, "s2c": None, "c2s": None, "grid": None, "cache": {}}


def profile_path():
    for p in PROFILE_CANDIDATES:
        if p and os.path.isfile(p):
            return p
    return None


def available():
    return _init() is not None


def _init():
    if _state["s2c"] is not None:
        return _state["profile"]
    p = profile_path()
    if p is None:
        return None
    srgb = ImageCms.createProfile("sRGB")
    cmyk = ImageCms.getOpenProfile(p)
    # intent 1 = relative colorimetric
    _state["s2c"] = ImageCms.buildTransform(srgb, cmyk, "RGB", "CMYK",
                                            renderingIntent=1)
    _state["c2s"] = ImageCms.buildTransform(cmyk, srgb, "CMYK", "RGB",
                                            renderingIntent=1)
    _state["profile"] = p
    return p


def srgb_to_lab(rgb):
    """sRGB 0..255 -> CIELAB D65. Computed directly: PIL's Lab mode round-trip
    returned values that made every dE come out as zero."""
    c = np.asarray(rgb, float).reshape(-1, 3) / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    m = np.array([[0.4124, 0.3576, 0.1805],
                  [0.2126, 0.7152, 0.0722],
                  [0.0193, 0.1192, 0.9505]])
    xyz = c @ m.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 216 / 24389, np.cbrt(xyz), (24389 / 27 * xyz + 16) / 116)
    return np.column_stack([116 * f[:, 1] - 16,
                            500 * (f[:, 0] - f[:, 1]),
                            200 * (f[:, 1] - f[:, 2])])


def cmyk_to_srgb(cmyk_pct):
    if _init() is None:
        raise RuntimeError("no CMYK profile available")
    a = (np.asarray(cmyk_pct, float).reshape(1, -1, 4) * 2.55)
    a = a.round().astype(np.uint8)
    img = ImageCms.applyTransform(Image.fromarray(a, "CMYK"), _state["c2s"])
    return np.asarray(img).reshape(-1, 3)


def _grid(step=2.5):
    if _state["grid"] is None:
        s = np.arange(0, 101, step)
        g = np.array(np.meshgrid(s, s, s, s, indexing="ij")).reshape(4, -1).T
        g = g[g.sum(1) <= TAC_MAX]
        _state["grid"] = (g, srgb_to_lab(cmyk_to_srgb(g)))
    return _state["grid"]


def to_cmyk(rgb):
    """Return (cmyk 0..1 tuple, proof sRGB tuple, TAC percent, dE)."""
    if _init() is None:
        raise RuntimeError("no CMYK profile available")
    key = tuple(int(v) for v in rgb)
    if key in _state["cache"]:
        return _state["cache"][key]
    c = ImageCms.applyTransform(Image.new("RGB", (1, 1), key),
                                _state["s2c"]).getpixel((0, 0))
    c = np.array(c, float) / 2.55
    if c.sum() > TAC_MAX:
        g, lab = _grid()
        d = np.sqrt(((lab - srgb_to_lab(key)) ** 2).sum(1))
        c = g[d.argmin()].astype(float)
    proof = tuple(int(v) for v in cmyk_to_srgb(c)[0])
    de = float(np.sqrt(((srgb_to_lab(proof) - srgb_to_lab(key)) ** 2).sum()))
    out = (tuple(round(v / 100.0, 4) for v in c), proof,
           round(float(c.sum()), 1), round(de, 2))
    _state["cache"][key] = out
    return out


def k_only(hex_or_level):
    """Neutral grey as K-only CMYK, so a grey ramp prints without colour cast.
    Accepts 'D2D2D2' or 0..255."""
    if isinstance(hex_or_level, str):
        v = int(hex_or_level[:2], 16)
    else:
        v = int(hex_or_level)
    return (0.0, 0.0, 0.0, round(1.0 - v / 255.0, 4))
