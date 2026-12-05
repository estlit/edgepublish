"""
PDF content-stream audit for print deliverables.

Checks the file as a printer reads it, not as a viewer draws it:
  - no DeviceRGB operator in a CMYK deliverable
  - no stroke thinner than the press minimum, and no 0-width hairline
  - every font embedded (reportlab's default initial font is an unembedded
    Helvetica; pass initialFontName to the canvas to avoid it)
  - page box equals the expected canvas size

Author: Roger Kim / Copyright (c) 2026 Roger Kim & EdgeChipLab
"""
import os
import re
import shutil
import subprocess

from .report import Report

# rg/RG = DeviceRGB, k/K = DeviceCMYK, g/G = DeviceGray
RGB_OP = re.compile(rb"(?<![A-Za-z0-9/])(?:[\d.]+\s+){3}(rg|RG)(?![A-Za-z0-9])")
CMYK_OP = re.compile(rb"(?<![A-Za-z0-9/])(?:[\d.]+\s+){4}(k|K)(?![A-Za-z0-9])")
GRAY_OP = re.compile(rb"(?<![A-Za-z0-9/])[\d.]+\s+(g|G)(?![A-Za-z0-9])")
LW_OP = re.compile(rb"(?<![A-Za-z0-9/])([\d.]+)\s+w(?![A-Za-z0-9])")


def _streams(reader):
    for i, page in enumerate(reader.pages, 1):
        try:
            data = page.get_contents().get_data()
        except AttributeError:
            data = b""
        yield i, data


def _columns(rule):
    """Column spans from pdffonts' dashed rule line.

    The columns must be sliced, not split on whitespace: a type of 'Type 1' or
    'CID TrueType' is two tokens, which shifts every later field and makes an
    embedded font read as unembedded.
    """
    spans, start = [], None
    for i, ch in enumerate(rule):
        if ch == "-" and start is None:
            start = i
        elif ch != "-" and start is not None:
            spans.append((start, i))
            start = None
    if start is not None:
        spans.append((start, len(rule)))
    return spans


def _fonts(path):
    """(rows, unembedded) via pdffonts; (None, None) if the tool is missing."""
    if shutil.which("pdffonts") is None:
        return None, None
    out = subprocess.run(["pdffonts", path], capture_output=True,
                         text=True).stdout
    lines = out.splitlines()
    if len(lines) < 2 or set(lines[1].strip()) - {"-", " "}:
        return [], []                      # no font table, so no font to check
    header = [h.strip() for h in lines[0].split()]
    spans = _columns(lines[1])
    try:
        emb_at = header.index("emb")
    except ValueError:
        return None, None                  # unexpected format; caller fails
    rows = [r for r in lines[2:] if r.strip()]
    bad = []
    for r in rows:
        name = r[spans[0][0]:spans[0][1]].strip() or "(unnamed)"
        if emb_at < len(spans):
            s, e = spans[emb_at]
            if r[s:e].strip() != "yes":
                bad.append(name)
    return rows, bad


def audit(path, min_stroke=0.25, want_cmyk=True, trim=None, verbose=False):
    """
    path        PDF to inspect
    min_stroke  minimum stroke width in points
    want_cmyk   True for a print deliverable; False for an RGB eBook PDF
    trim        (width_in, height_in) the first page must match
    """
    rep = Report("pdf ops")
    if not os.path.isfile(path):
        rep.failed("file", f"not found: {path}")
        return rep
    try:
        from pypdf import PdfReader
    except ImportError:
        rep.failed("dependency", "pypdf is not installed")
        return rep

    try:
        rd = PdfReader(path)
    except Exception as exc:
        rep.failed("open", f"{type(exc).__name__}: {exc}")
        return rep

    rgb = cmyk = gray = 0
    widths = []
    per_page_rgb = []
    for pg, data in _streams(rd):
        n = len(RGB_OP.findall(data))
        if n:
            per_page_rgb.append((pg, n))
        rgb += n
        cmyk += len(CMYK_OP.findall(data))
        gray += len(GRAY_OP.findall(data))
        widths += [float(w) for w in LW_OP.findall(data)]

    space = f"rgb={rgb} cmyk={cmyk} gray={gray} over {len(rd.pages)} page(s)"
    if want_cmyk:
        rep.add("colour space", rgb == 0,
                space + ("" if rgb == 0 else
                         f"; DeviceRGB on page(s) "
                         f"{', '.join(str(p) for p, _ in per_page_rgb[:8])}"))
    else:
        rep.passed("colour space", space)

    hair = [w for w in widths if w == 0.0]
    nonzero = [w for w in widths if w > 0.0]
    if not widths:
        rep.passed("stroke width", "no stroked path in the file")
    else:
        rep.add(f"min stroke >= {min_stroke:g}pt",
                bool(nonzero) and min(nonzero) >= min_stroke,
                f"{min(nonzero):.3f}pt" if nonzero
                else "all strokes are 0-width")
        rep.add("no 0-width hairline", not hair,
                f"{len(hair)} found" if hair else "none")

    rows, unembedded = _fonts(path)
    if rows is None:
        rep.failed("fonts embedded",
                   "pdffonts not found (install poppler-utils); not checked")
    else:
        rep.add("fonts embedded", not unembedded,
                f"{unembedded}" if unembedded else f"{len(rows)} font(s)")

    if trim is not None:
        tw, th = trim
        box = rd.pages[0].mediabox
        got = (round(float(box.width) / 72.0, 3),
               round(float(box.height) / 72.0, 3))
        rep.add(f"page {tw:g}x{th:g}in",
                abs(got[0] - tw) < 0.002 and abs(got[1] - th) < 0.002,
                f"{got[0]}x{got[1]}in")
    elif verbose:
        box = rd.pages[0].mediabox
        rep.passed("page size",
                   f"{float(box.width)/72:.3f}x{float(box.height)/72:.3f}in "
                   "(not checked, no trim given)")
    return rep
