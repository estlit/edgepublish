"""
Command-line front end.

Every auditor the command names must actually run. A target that is missing is
reported as a failed check, never skipped, and any sub-failure fails the run.

  python -m edgepublish_audit.cli --pdf cover.pdf --trim 17.612x8.750
  python -m edgepublish_audit.cli --image cover.png --size 1200x781 \
      --max-mb 2.5 --minimal-chunks

Author: Roger Kim / Copyright (c) 2026 Roger Kim & EdgeChipLab
"""
import argparse
import sys

from . import image_spec_audit, pdf_ops_audit
from .report import merge


def _pair(text, cast=float):
    a, b = text.lower().replace("*", "x").split("x")
    return cast(a), cast(b)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="edgepublish-audit")
    ap.add_argument("--pdf", help="print PDF to audit")
    ap.add_argument("--trim", help="expected page size in inches, e.g. 17.612x8.750")
    ap.add_argument("--min-stroke", type=float, default=0.25,
                    help="minimum stroke width in points (default 0.25)")
    ap.add_argument("--rgb", action="store_true",
                    help="deliverable is RGB (eBook), so DeviceRGB is allowed")
    ap.add_argument("--image", help="raster deliverable to audit")
    ap.add_argument("--size", help="expected pixel size, e.g. 1200x781")
    ap.add_argument("--max-mb", type=float, help="file size bound in MB")
    ap.add_argument("--mode", default="RGB", help="expected colour mode")
    ap.add_argument("--minimal-chunks", action="store_true",
                    help="demand a PNG with only IHDR/PLTE/IDAT/IEND")
    ap.add_argument("-v", "--verbose", action="store_true")
    a = ap.parse_args(argv)

    if not a.pdf and not a.image:
        ap.error("give at least one of --pdf or --image")

    reports = []
    if a.pdf:
        reports.append(pdf_ops_audit.audit(
            a.pdf,
            min_stroke=a.min_stroke,
            want_cmyk=not a.rgb,
            trim=_pair(a.trim) if a.trim else None,
            verbose=a.verbose))
    if a.image:
        reports.append(image_spec_audit.audit(
            a.image,
            size=_pair(a.size, int) if a.size else None,
            max_bytes=int(a.max_mb * 1048576) if a.max_mb else None,
            mode=a.mode,
            minimal_chunks=a.minimal_chunks,
            verbose=a.verbose))

    ok = True
    for r in reports:
        ok &= r.show()
        print()
    top = merge("deliverable", reports)
    ok &= top.show()
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
