# WAAM-Datasets

Single-bead wire arc additive manufacturing (WAAM) records for 316LSi and ER70S-6, with an evidence-tier audit. This repository is the shared dataset for three papers; each paper has its own code repository that cites this one.

## Contents
- `data/316LSi_source.xlsx`, `data/ER70S6_source.xlsx`: audited workbooks, unaltered.
- `data/processed_316LSi_tiered.csv`, `data/processed_ER70S6_tiered.csv`: one row per run with its evidence `tier`.
- `data/schema.json`: field definitions. Width is the half-height width (W2).
- `results/contested_316LSi_rows.csv`: 902 316LSi rows (100 height profiles) that appear under more than one setting.
- `code/tiers.py` (tier assignment), `code/contested_rows.py`, `code/audit_workbook.py` (generic workbook audit).

## Evidence tiers
- **A:** the recorded height is reproduced from component records stored in the workbook (316LSi: live formula over lower and upper profile columns; ER70S-6: Sheet1 equals the Sheet2 a+b components).
- **B (ER70S-6 only):** a total with no components and no conflict.
- **excluded:** typed over a formula, disagreeing with its components, or unsupported.

## Reproduce
```
pip install -r requirements.txt
python code/tiers.py
python code/contested_rows.py
```
Run from the repository root.

## Known issues
In the 316LSi sheet `L1`, 914 of 1010 height rows are typed numbers, not formulas; 902 rows share a height profile with rows at different settings; `STUDY-2` and `STUDY-3` duplicate `L1`. In the ER70S-6 workbook, 124 input cells lie outside the nominal protocol ranges, and 41 Sz values disagree with their `Sheet2` components. Widths are recorded values without stored components. Settled by the authors: WFS in in/min, wire 0.9 mm, A36 plate 150 x 100 x 9.5 mm, shielding gas 20 to 25 L/min, Keyence VR-6000. Still unresolved: the meaning of Sz and of the a and b components in the ER70S-6 workbook, the physical meaning of the lower and upper height blocks in the 316LSi workbook, and the lateral resolution of the scans.

## Status
Prepared for release; no DOI yet. Raw Keyence profilometry files and power-source logs are not available. No licence has been chosen: add a LICENSE file before release (data and code may use different licences).
