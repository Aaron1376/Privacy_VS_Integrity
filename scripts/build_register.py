"""Validate docs/risk_register.csv, write a Markdown table and the before/after heat map."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from pvi import risk_register as rr  # noqa: E402

ROOT = os.path.join(os.path.dirname(__file__), "..")
SRC = os.path.join(ROOT, "docs", "risk_register.csv")
if not os.path.exists(SRC):
    sys.exit(f"missing {os.path.normpath(SRC)}: see src/pvi/risk_register.py (REQUIRED) for the expected columns")
rows = rr.priority_order(rr.load(SRC))
lines = ["| ID | Risk | L | I | Raw | Band | Control | L' | I' | Residual | Band |", "|---|---|---|---|---|---|---|---|---|---|---|"]
for r in rows:
    lines.append(f"| {r['id']} | {r['risk']} | {r['L']} | {r['I']} | {r['raw']} | {r['band_raw']} | {r['control']} | {r['L_res']} | {r['I_res']} | {r['residual']} | {r['band_res']} |")
open(os.path.join(ROOT, "docs", "risk_register.md"), "w", encoding="utf-8").write("# Risk register (sorted by residual risk)\n\n" + "\n".join(lines) + "\n\nJustifications and evidence per cell are in `risk_register.csv`.\n")
rr.heatmap(rows, os.path.join(ROOT, "results", "preliminary", "fig_risk_heatmap.png"))
print("\n".join(lines))
