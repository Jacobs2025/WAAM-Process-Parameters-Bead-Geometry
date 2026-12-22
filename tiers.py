"""Evidence tiers. Tier A: the recorded height can be reproduced from component records stored in the workbook.
316LSi: G:M is a live formula over the lower+upper raw profile columns (BK:BY). ER70S-6: Sheet1 Sz equals the Sheet2 a+b components in every position.
Tier B (ER70S-6 only): single total with no components, no conflict. Writes data/processed_*_tier.csv"""
import openpyxl, re, numpy as np, pandas as pd
isn = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
X = ["voltage_V", "wfs_setpoint", "travel_speed_mm_min", "ctwd_mm"]
# ---------- 316LSi ----------
f = "data/316LSi_source.xlsx"
wf, wv = openpyxl.load_workbook(f), openpyxl.load_workbook(f, data_only=True)
WCOLS = (28, 34, 40, 46, 52)   # 1-based: AB, AH, AN, AT, AZ
for sh in ("L1", "L2"):
    assert all(wv[sh].cell(2, c).value == "W2" for c in WCOLS), "width columns are not W2"
rows = []
for sh in ("L1", "L2"):
    ws, wsf = wv[sh], wf[sh]
    for r in range(3, ws.max_row + 1):
        u = [ws.cell(r, c).value for c in range(2, 6)]
        h = [ws.cell(r, c).value for c in range(8, 13)]            # P1..P5
        w = [ws.cell(r, c).value for c in WCOLS]   # W2 (z = 0.5) at P1..P5
        if not all(map(isn, u + h + w)): continue
        linked = sh == "L1" and str(wsf.cell(r, 7).value).startswith("=")
        lo = [ws.cell(r, c).value for c in range(64, 69)]; up = [ws.cell(r, c).value for c in range(72, 77)]
        rec = [(a if isn(a) else 0) + (b if isn(b) else 0) for a, b in zip(lo, up)]
        ok = linked and all(abs(a - b) < 0.006 for a, b in zip(rec, h))
        rows.append(dict(exp_id=f"SS-{sh}-{r:04d}", source_sheet=sh, source_row=r, **dict(zip(X, map(float, u))),
                         h_mean_mm=np.mean(h), h_var_mm2=np.var(h), w_mean_mm=np.mean(w), w_var_mm2=np.var(w),
                         aspect_ratio=np.mean(h) / np.mean(w), tier="A" if ok else "excluded"))
ss = pd.DataFrame(rows)
# ---------- ER70S-6 ----------
g = "data/ER70S6_source.xlsx"; c = openpyxl.load_workbook(g); s1, s2 = c["Sheet1"], c["Sheet2"]
pat = re.compile(r"^(\d+(?:\.\d+)?)\+(\d+(?:\.\d+)?)$")
comp = {}
for r in range(2, s2.max_row + 1):
    i = s2.cell(r, 1).value
    if isn(i) and s2.cell(r, 2).value is not None: comp.setdefault(int(i), r)
rows = []
for r in range(2, s1.max_row + 1):
    i = s1.cell(r, 1).value
    if not isn(i): continue
    u = [s1.cell(r, k).value for k in range(2, 6)]; v = [s1.cell(r, k).value for k in range(6, 19)]
    if not all(map(isn, u + v)): continue
    tier = "excluded"
    if int(i) in comp:
        w = [s2.cell(comp[int(i)], k).value for k in range(6, 19)]
        ms = [pat.match(x.strip()) if isinstance(x, str) else None for x in w]
        if all(ms) and all(abs(float(m[1]) + float(m[2]) - b) <= 0.0105 for m, b in zip(ms, v)): tier = "A"
        elif all(isn(x) and abs(x - b) <= 0.0105 for x, b in zip(w, v)): tier = "B"
    else: tier = "B"
    rows.append(dict(exp_id=f"CS-{int(i):04d}", source_sheet="Sheet1", source_row=r, **dict(zip(X, map(float, u))),
                     h_mean_mm=np.mean(v), h_var_mm2=np.var(v), tier=tier))
cs = pd.DataFrame(rows)
for d in (cs, ss): d["condition_id"] = d.groupby(X).ngroup()
cs.to_csv("data/processed_ER70S6_tiered.csv", index=False); ss.to_csv("data/processed_316LSi_tiered.csv", index=False)
print(cs.tier.value_counts().to_dict(), ss.tier.value_counts().to_dict())
for n, d in (("CS", cs), ("SS", ss)):
    a = d[d.tier == "A"]; print(n, "A runs", len(a), "settings", a.condition_id.nunique(), "ranges", {k: (a[k].min(), a[k].max()) for k in X})
