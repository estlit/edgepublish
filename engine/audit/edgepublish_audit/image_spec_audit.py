"""
Raster deliverable audit: pixel size, mode, file size, filename, PNG chunks.

Written after an upload form rejected a cover that was exactly the demanded
1200x781. The pixel size was right; a C2PA content-credentials chunk (caBX)
was the difference. A minimal PNG carrying only IHDR / IDAT / IEND went
through, so the chunk whitelist is part of the check, not an afterthought.

Author: Roger Kim / Copyright (c) 2026 Roger Kim & EdgeChipLab
"""
import os
import re
import struct

from PIL import Image

from .report import Report

# Chunks a strict uploader tolerates. Everything else is reported.
MINIMAL_PNG_CHUNKS = {"IHDR", "PLTE", "IDAT", "IEND"}
FILENAME_RE = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*\.(png|jpg|jpeg)$")


def png_chunks(path):
    """Yield chunk type codes in file order."""
    with open(path, "rb") as f:
        if f.read(8) != b"\x89PNG\r\n\x1a\n":
            raise ValueError("not a PNG file")
        while True:
            head = f.read(8)
            if len(head) < 8:
                raise ValueError("truncated PNG")
            length, kind = struct.unpack(">I", head[:4])[0], head[4:].decode("latin1")
            f.seek(length + 4, 1)           # payload + CRC
            yield kind
            if kind == "IEND":
                return


def strip_png(src, dst, keep=MINIMAL_PNG_CHUNKS):
    """Rewrite a PNG keeping only whitelisted chunks. Returns dropped types."""
    dropped = []
    with open(src, "rb") as f:
        data = f.read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG file")
    out = bytearray(data[:8])
    i = 8
    while i < len(data):
        length = struct.unpack(">I", data[i:i + 4])[0]
        kind = data[i + 4:i + 8].decode("latin1")
        block = data[i:i + 12 + length]
        if kind in keep:
            out += block
        else:
            dropped.append(kind)
        i += 12 + length
        if kind == "IEND":
            break
    with open(dst, "wb") as f:
        f.write(out)
    return dropped


def audit(path, size=None, max_bytes=None, mode="RGB", fmt=None,
          ascii_only_labels=None, minimal_chunks=False, verbose=False):
    """
    path               image to inspect
    size               (w, h) exact pixel size demanded
    max_bytes          upper file-size bound
    mode               expected PIL mode, e.g. RGB
    fmt                expected PIL format, e.g. PNG; inferred from the
                       extension when omitted
    ascii_only_labels  ledger labels that must hold no non-ASCII character,
                       for an upload form that accepts Latin text only
    minimal_chunks     True to demand a PNG carrying only IHDR/PLTE/IDAT/IEND
    """
    rep = Report("image spec")
    if not os.path.isfile(path):
        rep.failed("file", f"not found: {path}")
        return rep

    try:
        im = Image.open(path)
        im.load()
    except Exception as exc:
        rep.failed("open", f"{type(exc).__name__}: {exc}")
        return rep

    nbytes = os.path.getsize(path)
    name = os.path.basename(path)
    want_fmt = fmt or {"png": "PNG", "jpg": "JPEG",
                       "jpeg": "JPEG"}.get(name.rsplit(".", 1)[-1].lower())

    if size is None:
        rep.failed("pixel size", f"no size demanded; got {im.size}")
    else:
        rep.add(f"pixel size {size[0]}x{size[1]}", tuple(im.size) == tuple(size),
                f"{im.size[0]}x{im.size[1]}")

    rep.add("colour mode", im.mode == mode, f"{im.mode} (want {mode})")
    if want_fmt is None:
        rep.failed("format", f"unknown extension in {name!r}")
    else:
        rep.add("format", im.format == want_fmt,
                f"{im.format} (want {want_fmt})")

    if max_bytes is None:
        rep.passed("file size", f"{nbytes/1048576:.2f} MB (no bound given)")
    else:
        rep.add(f"file size < {max_bytes/1048576:.2f} MB", nbytes < max_bytes,
                f"{nbytes/1048576:.2f} MB")

    rep.add("filename lowercase-hyphen", bool(FILENAME_RE.fullmatch(name)), name)

    if ascii_only_labels is not None:
        bad = [s for s in ascii_only_labels if not s.isascii()]
        rep.add("labels ASCII only", not bad, bad or f"{len(ascii_only_labels)} label(s)")

    if im.format == "PNG":
        try:
            kinds = list(png_chunks(path))
        except ValueError as exc:
            rep.failed("png chunks", str(exc))
        else:
            extra = [k for k in kinds if k not in MINIMAL_PNG_CHUNKS]
            if minimal_chunks:
                rep.add("png chunks minimal", not extra,
                        f"extra: {extra}" if extra else "IHDR/IDAT/IEND only")
            else:
                rep.passed("png chunks",
                           f"{len(kinds)} chunk(s)"
                           + (f", non-minimal: {extra}" if extra else ""))
            if "caBX" in kinds:
                rep.failed("no content credentials",
                           "caBX present; strip it before upload")
            elif verbose:
                rep.passed("no content credentials", "caBX absent")
    return rep
