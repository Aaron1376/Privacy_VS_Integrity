"""Run the follow-up probes (Priority 2) at a chosen scale and write CSVs to --out.

Each probe accepts --seeds so seeds can be split across processes (every run is seeded).
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import torch  # noqa: E402

torch.set_num_threads(int(os.environ.get("PVI_THREADS", "1")))
from pvi.probes import backdoor, flower_check, gate, malicious_server, realism  # noqa: E402

PROBES = {
    "scaling": lambda scale, out, seeds: backdoor.run_scaling(scale, f"{out}/backdoor_scaling.csv", seeds),
    "dba": lambda scale, out, seeds: backdoor.run_dba(scale, f"{out}/backdoor_dba.csv", seeds),
    "gate": lambda scale, out, seeds: gate.run(scale, f"{out}/release_gate.csv", seeds),
    "schedules": lambda scale, out, seeds: realism.run(scale, f"{out}/attack_schedules.csv", seeds),
    "malserver": lambda scale, out, seeds: malicious_server.run(scale, f"{out}/malicious_server.csv", seeds),
    "flower": lambda scale, out, seeds: flower_check.run(scale, f"{out}/flower_check.csv", seeds),
}

ap = argparse.ArgumentParser()
ap.add_argument("--scale", default="full", choices=["smoke", "quick", "full"])
ap.add_argument("--out", default="results/full")
ap.add_argument("--only", default="", help="comma list of: " + ",".join(PROBES))
ap.add_argument("--seeds", default="", help="comma list of seeds (default: the scale's seeds)")
ap.add_argument("--data", default="synthetic", choices=["synthetic", "shakespeare"])
a = ap.parse_args()
from pvi import scale as _scale  # noqa: E402

_scale.DATASET = a.data
seeds = [int(s) for s in a.seeds.split(",")] if a.seeds else None
for name in [p for p in PROBES if not a.only or p in a.only.split(",")]:
    PROBES[name](a.scale, a.out, seeds)
