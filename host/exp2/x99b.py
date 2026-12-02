"""X99b (SPEC/experiments.md X99b, fixed before computing): X99 re-analysed on the hardware-feasible grid (Ts <= 32,768).

    cd host && python3 -P exp2/x99b.py   # -> results/X99b_hw_grid.md
"""
import sys as _s, pathlib as _p
_s.path.insert(0, str(_p.Path(__file__).resolve().parent))
import pandas as pd  # noqa: E402
import x99  # noqa: E402
from x52 import ROOT  # noqa: E402

src = pd.read_csv(x99.CURVES, dtype={"group": str})
keep = ~src.struct.str.contains("Ts=65536", regex=False)
tmp = ROOT / "results" / "X99b_curves_hwgrid.csv.gz"
src[keep].to_csv(tmp, index=False, compression="gzip")
x99.CURVES = tmp
out = ROOT / "results" / "X99_extended.md"
saved = out.read_text()
_s.argv = ["x99b.py", "--analyse"]
x99.main()
txt = out.read_text().replace("# X99: extended Ts grid", "# X99b: X99 on the hardware-feasible grid (Ts <= 32,768; Ts = 65,536 removed) - extended Ts grid")
(ROOT / "results" / "X99b_hw_grid.md").write_text(txt)
out.write_text(saved)                          # keep X99's own report unchanged
