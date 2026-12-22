#!/usr/bin/env python3
"""Audit an experimental workbook without changing any value.

Example:
  python audit_workbook.py data.xlsx --sheet L1 --first-row 3 --id-col A \
      --input-cols B:E --ranges B:10-26,C:75-500,D:75-500,E:8-20 --profile-cols G:M \
      --out findings.csv --mark marked.xlsx

Writes findings.csv (one row per issue). With --mark, also writes a copy of the workbook in which
flagged cells get a grey fill and an AUDIT sheet lists every finding. Original is never edited."""
import argparse, collections, csv, re, sys
import openpyxl
from openpyxl.styles import PatternFill
from openpyxl.utils import column_index_from_string as ci, get_column_letter as cl

isn = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)

def span(s):
    a, b = s.split(":"); return range(ci(a), ci(b) + 1)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("workbook"); p.add_argument("--sheet", required=True)
    p.add_argument("--first-row", type=int, default=2); p.add_argument("--id-col", default="A")
    p.add_argument("--input-cols", required=True); p.add_argument("--ranges", default="")
    p.add_argument("--profile-cols", default=""); p.add_argument("--precision", type=int, default=2)
    p.add_argument("--out", default="findings.csv"); p.add_argument("--mark", default="")
    a = p.parse_args()
    wf = openpyxl.load_workbook(a.workbook); wv = openpyxl.load_workbook(a.workbook, data_only=True)
    f, v = wf[a.sheet], wv[a.sheet]
    inputs = list(span(a.input_cols)); prof = list(span(a.profile_cols)) if a.profile_cols else []
    rng = {}
    for item in filter(None, a.ranges.split(",")):
        col, lim = item.split(":"); lo, hi = lim.split("-"); rng[ci(col)] = (float(lo), float(hi))
    out = []; add = lambda r, c, cat, obs: out.append((a.sheet, f"{cl(c)}{r}", cat, obs))
    rows = [r for r in range(a.first_row, v.max_row + 1) if any(v.cell(r, c).value is not None for c in inputs + prof)]
    # inputs
    for r in rows:
        for c in inputs:
            x = v.cell(r, c).value
            if not isn(x): add(r, c, "Non-numeric or blank input", repr(x))
            elif c in rng and not rng[c][0] <= x <= rng[c][1]: add(r, c, "Input outside declared range", f"{x} not in {rng[c]}")
    # typed over formula: column pattern from the first row that holds a formula
    for c in prof:
        tpl = None
        for r in rows:
            t = f.cell(r, c).value
            if isinstance(t, str) and t.startswith("="): tpl = (r, t); break
        if not tpl: continue
        r0, t0 = tpl
        for r in rows:
            x = f.cell(r, c).value
            expect = re.sub(rf"(?<=[A-Z]){r0}(?!\d)", str(r), t0)
            if x != expect: add(r, c, "Typed value or formula differs from column pattern", repr(x))
    # reused profiles under different settings
    groups = collections.defaultdict(list)
    for r in rows:
        prow = tuple(round(v.cell(r, c).value, a.precision) if isn(v.cell(r, c).value) else None for c in prof)
        if prof and all(x is not None for x in prow):
            groups[prow].append((r, tuple(v.cell(r, c).value for c in inputs)))
    for prow, L in groups.items():
        if len({s for _, s in L}) > 1:
            for r, _ in L: add(r, prof[0], "Profile identical to rows with different settings", f"{len(L)} rows share it")
    with open(a.out, "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["sheet", "cell", "issue", "observed"]); w.writerows(out)
    print(collections.Counter(o[2] for o in out)); print(f"{len(out)} findings -> {a.out}")
    if a.mark:
        grey = PatternFill("solid", fgColor="FF7F7F7F")
        for _, cell, _, _ in out: wf[a.sheet][cell].fill = grey
        s = wf.create_sheet("AUDIT"); s.append(["Sheet", "Cell", "Issue", "Observed"])
        for o in out: s.append(list(o))
        wf.save(a.mark); print("marked copy ->", a.mark)

if __name__ == "__main__": sys.exit(main())
