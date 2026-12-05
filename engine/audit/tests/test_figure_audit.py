"""
Regression cases for figure_audit, built from a real defect.

The PE_OS diagram of the Level 5 cover shipped with the MAC input taps moved
right, because in the first layout the b tap ran straight through the b_reg
box. That defect was found by eye on a 2x render; these cases prove the
geometry audit now finds it from the ledger alone.

Text advance widths are hardcoded from a one-off pdfmetrics measurement so the
test needs no font files.

Author: Roger Kim / Copyright (c) 2026 Roger Kim & EdgeChipLab
"""
from edgepublish_audit import Ledger, cubic
from edgepublish_audit import figure_audit

CANVAS = (1200, 781)

# Inter SemiBold advance widths, measured once.
WIDTH = {"a_in": 36.0, "a_out": 45.0, "b_in": 35.0, "b_out": 44.0,
         "a_reg": 42.0, "b_reg": 42.0, "acc_reg": 56.0, "PE_OS": 51.0,
         "osnote": 103.0, "tap_a_lbl": 28.0, "tap_b_lbl": 28.0}


def pe_ledger(bxv, tap_a, tap_b, a_reg):
    """One PE_OS diagram. bxv is the b column, tap_* the branch columns."""
    L = Ledger()
    bx0, by0, bx1, by1 = 272, 360, 942, 606
    ay, my = 414, 548
    ar0, ar1 = a_reg

    L.box("PE", bx0, by0, bx1, by1, "node")
    L.text_box("PE_OS", bx1 - 18, by0 + 26, WIDTH["PE_OS"], 14, "right")

    # A path: a_in -> a_reg -> a_out
    L.path("w_a_in", [(150, ay), (bx0, ay)], owner=("PE", "a_in"))
    L.head("w_a_in", bx0, ay)
    L.text_box("a_in", 140, ay + 5, WIDTH["a_in"], 16, "right")
    L.path("w_a_reg", [(bx0, ay), (ar0, ay)], owner=("PE", "a_reg"))
    L.box("a_reg", ar0, ay - 23, ar1, ay + 23, "node")
    L.text_box("a_reg", (ar0 + ar1) / 2, ay + 5, WIDTH["a_reg"], 15, "center")
    L.path("w_a_out", [(ar1, ay), (1052, ay)], owner=("PE", "a_reg", "a_out"))
    L.head("w_a_out", 1052, ay)
    L.text_box("a_out", 1062, ay + 5, WIDTH["a_out"], 16)

    # B path: b_in -> b_reg -> b_out
    L.path("w_b_in", [(bxv, 316), (bxv, by0)], owner=("PE", "b_in"))
    L.head("w_b_in", bxv, by0)
    L.text_box("b_in", bxv - 14, 330, WIDTH["b_in"], 16, "right")
    L.path("w_b_reg", [(bxv, by0), (bxv, 452)], owner=("PE", "b_reg"))
    L.box("b_reg", bxv - 64, 452, bxv + 64, 498, "node")
    L.text_box("b_reg", bxv, 480, WIDTH["b_reg"], 15, "center")
    L.path("w_b_out", [(bxv, 498), (bxv, 664)], owner=("PE", "b_reg", "b_out"))
    L.head("w_b_out", bxv, 664)
    L.text_box("b_out", bxv + 14, 662, WIDTH["b_out"], 16)

    # MAC taps. Each tap is taken BEFORE its register, so a_reg and b_reg are
    # deliberately NOT owners: a tap that touches its own register is routing
    # the registered value, which is the wrong signal.
    L.path("tap_a", [(tap_a, ay), (tap_a, my - 14), (640, my - 14)],
           owner=("PE", "mul", "tap_a_lbl"))
    L.path("tap_b", [(bxv, 390), (tap_b, 390), (tap_b, my + 14), (640, my + 14)],
           owner=("PE", "mul", "tap_b_lbl"))
    L.head("tap_a", 640, my - 14)
    L.head("tap_b", 640, my + 14)
    L.dot("j_a", tap_a, ay)
    L.dot("j_b", bxv, 390)
    L.text_box("tap_a_lbl", 636, my - 24, WIDTH["tap_a_lbl"], 11.5, "right")
    L.text_box("tap_b_lbl", 636, my + 4, WIDTH["tap_b_lbl"], 11.5, "right")

    L.box("mul", 647, my - 21, 689, my + 21, "node")
    L.path("w_mul", [(689, my), (746, my)], owner=("PE", "mul", "add"))
    L.head("w_mul", 746, my)
    L.box("add", 747, my - 21, 789, my + 21, "node")
    L.path("w_add", [(789, my), (826, my)], owner=("PE", "add", "acc_reg"))
    L.head("w_add", 826, my)
    L.box("acc_reg", 826, my - 25, 930, my + 25, "node")
    L.text_box("acc_reg", 878, my + 5, WIDTH["acc_reg"], 15, "center")

    # Feedback arc, sampled so the curve is checked like any other wire.
    L.path("w_fb", cubic((878, my - 25), (878, my - 74),
                         (768, my - 74), (768, my - 23), n=24),
           owner=("PE", "acc_reg", "add"))
    L.head("w_fb", 768, my - 23)
    L.text_box("osnote", 823, my - 84, WIDTH["osnote"], 12.5, "center")
    return L


def _expect(name, rep, want_ok, want_kind=None):
    ok = rep.ok == want_ok
    if want_kind is not None:
        ok &= any(want_kind in label for label, good, _ in rep.checks if not good)
    print(f"  {'OK  ' if ok else 'FAIL'} {name:40s} "
          f"{'PASS' if rep.ok else 'FAIL'} "
          f"({rep.n_failed} finding(s))")
    if not ok or rep.n_failed:
        for label, good, detail in rep.checks:
            if not good:
                print(f"         - {label}: {detail}")
    return ok


def run():
    fails = 0
    print("test_figure_audit")

    # The shipped defect: b tap at x=304 crosses b_reg spanning x 292..420.
    before = pe_ledger(bxv=356, tap_a=452, tap_b=304, a_reg=(470, 598))
    fails += not _expect("PE before the fix is rejected",
                         figure_audit.audit(before, canvas=CANVAS),
                         False, "path/box")

    after = pe_ledger(bxv=420, tap_a=500, tap_b=320, a_reg=(520, 648))
    fails += not _expect("PE after the fix passes",
                         figure_audit.audit(after, canvas=CANVAS), True)

    # A floating arrowhead: the FSM self-loop once drew a head with no path.
    L = Ledger()
    L.path("loop", cubic((390, 410), (430, 370), (310, 370), (350, 410)))
    L.head("loop", 350, 410)
    L.head("stray", 300, 500)
    fails += not _expect("floating arrowhead is rejected",
                         figure_audit.audit(L, canvas=CANVAS),
                         False, "floating head")

    # A junction dot on a bend of one path is not a junction.
    L = Ledger()
    L.path("bend", [(100, 100), (200, 100), (200, 200)])
    L.dot("corner", 200, 100)
    fails += not _expect("dot on a single bend is rejected",
                         figure_audit.audit(L, canvas=CANVAS),
                         False, "junction dot")

    L = Ledger()
    L.path("p1", [(100, 100), (300, 100)])
    L.path("p2", [(200, 100), (200, 300)])
    L.dot("tee", 200, 100)
    fails += not _expect("dot where two paths meet passes",
                         figure_audit.audit(L, canvas=CANVAS), True)

    # A mistyped owner must fail, not quietly widen the whitelist.
    L = Ledger()
    L.box("b_reg", 100, 100, 200, 200, "node")
    L.path("tap", [(150, 50), (150, 250)], owner=("b_regg",))
    fails += not _expect("unknown owner name is rejected",
                         figure_audit.audit(L, canvas=CANVAS),
                         False, "bad owner")

    # Overlapping labels.
    L = Ledger()
    L.text_box("one", 100, 100, 60, 16)
    L.text_box("two", 140, 100, 60, 16)
    fails += not _expect("overlapping labels are rejected",
                         figure_audit.audit(L, canvas=CANVAS),
                         False, "label/label")

    # Canvas overflow, and a missing canvas argument.
    L = Ledger()
    L.text_box("wide", 1190, 100, 60, 16)
    fails += not _expect("canvas overflow is rejected",
                         figure_audit.audit(L, canvas=CANVAS),
                         False, "canvas")
    L = Ledger()
    L.text_box("fine", 100, 100, 60, 16)
    fails += not _expect("missing canvas is rejected, not skipped",
                         figure_audit.audit(L), False, "no canvas")

    # Pixel tolerances handed to an inch ledger are a unit mix-up, and must be
    # reported as a configuration error rather than collide everything.
    L = Ledger()
    L.text_box("a", 1.0, 2.0, 3.0, 0.5)
    L.text_box("b", 1.0, 3.0, 3.0, 0.5)
    fails += not _expect("pixel tolerance on an inch ledger is rejected",
                         figure_audit.audit(L, canvas=(17.61, 8.75)),
                         False, "tolerance")
    fails += not _expect("inch tolerance on an inch ledger passes",
                         figure_audit.audit(L, canvas=(17.61, 8.75),
                                            clear_pad=0.04, label_pad=0.02,
                                            head_tol=0.02), True)

    # An empty ledger must not pass: nothing checked is not a pass.
    fails += not _expect("empty ledger does not pass",
                         figure_audit.audit(Ledger()), False)

    print(f"test_figure_audit: {'PASS' if not fails else f'FAIL ({fails})'}")
    return fails == 0


if __name__ == "__main__":
    import sys
    sys.exit(0 if run() else 1)
