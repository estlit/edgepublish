"""
Cases for the pdffonts table parser.

The first version split each row on whitespace and read field 3 as the 'emb'
column. A font type of 'Type 1' or 'CID TrueType' is two tokens, so every
later field shifted and a properly embedded font was reported as unembedded -
a false failure, which is as damaging as a missed one.

Author: Roger Kim / Copyright (c) 2026 Roger Kim & EdgeChipLab
"""
from edgepublish_audit.pdf_ops_audit import _columns, _fonts

TABLE = """\
name                                 type              encoding         emb sub uni object ID
------------------------------------ ----------------- ---------------- --- --- --- ---------
BAAAAA+LiberationSans-Bold           TrueType          WinAnsi          yes yes yes      7  0
FAAAAA+NotoSansCJKsc-Regular         Type 1            Builtin          yes yes yes     23  0
GAAAAA+SomeCJK                       CID TrueType      Identity-H       yes yes yes     31  0
Helvetica                            Type 1            Standard         no  no  no      44  0
"""


def _parse(text):
    """Run the row logic of _fonts against a fixed table."""
    lines = text.splitlines()
    header = [h.strip() for h in lines[0].split()]
    spans = _columns(lines[1])
    emb_at = header.index("emb")
    bad = []
    for r in lines[2:]:
        if not r.strip():
            continue
        name = r[spans[0][0]:spans[0][1]].strip()
        s, e = spans[emb_at]
        if r[s:e].strip() != "yes":
            bad.append(name)
    return bad


def _row(name, ok, detail=""):
    print(f"  {'OK  ' if ok else 'FAIL'} {name:46s} {detail}")
    return ok


def run():
    fails = 0
    print("test_pdf_fonts")

    spans = _columns(TABLE.splitlines()[1])
    fails += not _row("rule yields seven columns", len(spans) == 7, len(spans))

    bad = _parse(TABLE)
    fails += not _row("only the unembedded font is flagged",
                      bad == ["Helvetica"], bad)
    fails += not _row("a two-token type does not shift the emb column",
                      "FAAAAA+NotoSansCJKsc-Regular" not in bad
                      and "GAAAAA+SomeCJK" not in bad)

    rows, bad = _fonts("/nonexistent-file.pdf")
    fails += not _row("a file with no font table yields no flag",
                      rows == [] or rows is None, f"rows={rows}")

    print(f"test_pdf_fonts: {'PASS' if not fails else f'FAIL ({fails})'}")
    return fails == 0


if __name__ == "__main__":
    import sys
    sys.exit(0 if run() else 1)
