"""
Cases for print_layout_audit: spine width, safe zones, barcode exclusion.

The spine figure is the one that went wrong first: measuring the KDP template's
guide-line outer edges gave 0.375in for a 160-page white-paper interior, while
the guide-line centres and the published formula both give 0.360in.

Author: Roger Kim / Copyright (c) 2026 Roger Kim & EdgeChipLab
"""
from edgepublish_audit import CoverGeometry, Ledger, spine_width
from edgepublish_audit import print_layout_audit


def _row(name, ok, detail=""):
    print(f"  {'OK  ' if ok else 'FAIL'} {name:40s} {detail}")
    return ok


def run():
    fails = 0
    print("test_print_layout")

    s = spine_width(160, "white")
    fails += not _row("160p white spine is 0.3603in",
                      abs(s - 0.3603) < 0.0005, f"{s:.4f}in")

    g = CoverGeometry(8.5, 8.5, 160, "white")
    fails += not _row("canvas is 17.6103 x 8.750in",
                      abs(g.width - 17.6103) < 0.001
                      and abs(g.height - 8.75) < 0.001,
                      f"{g.width:.4f} x {g.height:.4f}in")

    for bad, why in ((161, "odd page count"), (12, "below the minimum")):
        try:
            spine_width(bad, "white")
            ok = False
        except ValueError:
            ok = True
        fails += not _row(f"rejects {why}", ok, f"pages={bad}")
    try:
        spine_width(160, "newsprint")
        ok = False
    except ValueError:
        ok = True
    fails += not _row("rejects an unknown paper", ok)

    # A title safely inside the front safe zone, with a recorded colour.
    # Geometry here is in inches, so the type size goes in inches too:
    # 36pt = 0.5in. Mixing points into an inch ledger inflates every text box.
    PT = 1.0 / 72.0
    L = Ledger()
    L.text_box("title", g.safe_front[0], 2.0, 3.0, 36 * PT, region="front")
    L.color("ink", (241, 229, 200))
    rep = print_layout_audit.audit(L, g, require_cmyk=False)
    # The colour check needs an ICC profile; ignore its verdict here and look
    # only at the layout checks.
    layout_bad = [c for c in rep.checks
                  if not c[1] and not c[0].startswith(("TAC", "colour"))]
    fails += not _row("title inside the safe zone passes", not layout_bad,
                      layout_bad or "clean")

    # One step left of the front safe zone must fail.
    L = Ledger()
    L.text_box("title", g.safe_front[0] - 0.01, 2.0, 3.0, 36 * PT,
               region="front")
    rep = print_layout_audit.audit(L, g, require_cmyk=False)
    fails += not _row("title past the safe zone is rejected",
                      any("safe zone" in c[0] for c in rep.checks if not c[1]))

    # Something dropped into the barcode exclusion zone on the back cover.
    bx0, by0, bx1, by1 = g.barcode
    L = Ledger()
    L.box("blurb", bx0 + 0.1, by0 + 0.1, bx0 + 0.5, by0 + 0.3,
          "text", "back")
    rep = print_layout_audit.audit(L, g, require_cmyk=False)
    fails += not _row("element over the barcode is rejected",
                      any("barcode" in c[0] or "safe zone" in c[0]
                          for c in rep.checks if not c[1]))

    # An unknown region must fail rather than go unchecked.
    L = Ledger()
    L.text_box("stray", 1.0, 2.0, 1.0, 12 * PT, region="flap")
    rep = print_layout_audit.audit(L, g, require_cmyk=False)
    fails += not _row("unknown region is rejected",
                      any("region" in c[0] for c in rep.checks if not c[1]))

    # An empty ledger is a failure, not a pass.
    rep = print_layout_audit.audit(Ledger(), g, require_cmyk=False)
    fails += not _row("empty ledger does not pass", not rep.ok)

    print(f"test_print_layout: {'PASS' if not fails else f'FAIL ({fails})'}")
    return fails == 0


if __name__ == "__main__":
    import sys
    sys.exit(0 if run() else 1)
