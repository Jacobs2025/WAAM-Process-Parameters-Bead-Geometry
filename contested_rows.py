"""List 316LSi rows whose seven-position height profile also appears under different settings. Writes results/contested_316LSi_rows.csv and prints counts."""
import collections, csv, openpyxl
isn = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)
ws = openpyxl.load_workbook("data/316LSi_source.xlsx", data_only=True)["L1"]
rows = []
for r in range(3, ws.max_row + 1):
    u = [ws.cell(r, c).value for c in range(2, 6)]; h = tuple(ws.cell(r, c).value for c in range(7, 14))
    if all(map(isn, u)) and all(map(isn, h)): rows.append((r, ws.cell(r, 1).value, tuple(u), h))
g = collections.defaultdict(list)
for r in rows: g[r[3]].append(r)
bad = {h: L for h, L in g.items() if len({x[2] for x in L}) > 1}
with open("results/contested_316LSi_rows.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["source_sheet", "source_row", "run_label", "voltage_V", "wfs_setpoint", "travel_speed_mm_min", "ctwd_mm", "profile_group"])
    for k, (h, L) in enumerate(sorted(bad.items()), 1):
        for r, lab, u, _ in L: w.writerow(["L1", r, lab, *u, k])
print(len(rows), "rows with complete profile;", len(bad), "profiles under >1 setting;", sum(len(L) for L in bad.values()), "rows")
