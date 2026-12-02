"""Cross-check: the same attacks and controls run through Flower's server loop and DP wrapper.

Question: do the headline backdoor results depend on the in-repo simulator? Each condition runs
twice on the same data and seed, once with ``fl.run_federation`` and once with
``flower_adapter.run_flower_federation``. Only the conditions Flower can express natively are
included (no secure-aggregation visibility model, no robust aggregation rules).
"""

from __future__ import annotations

import time

from ..fl import AttackConfig, run_federation
from ..scale import SCALES
from .backdoor import ATTACKS, DEFENSES
from .common import base_cfg, data_for, write_csv

CHECK_ATTACKS = ("none", "trigger_naive", "edgecase_normmatch")
CHECK_DEFENSES = ("open", "clip", "clip_dp")


def run(scale: str = "full", out: str = "results/full/flower_check.csv", seeds=None):
    import importlib.util

    if importlib.util.find_spec("flwr") is None:
        print("[flower] flwr is not installed (pip install flwr); skipping the Flower cross-check")
        return []
    from ..flower_adapter import run_flower_federation

    rows, t0 = [], time.time()
    for seed in seeds if seeds is not None else SCALES[scale]["seeds"]:
        data = data_for(scale, seed)
        for a in CHECK_ATTACKS:
            for d in CHECK_DEFENSES:
                kw = {k: v for k, v in DEFENSES[d].items() if k in ("use_clip", "noise_multiplier")}
                cfg = base_cfg(scale, seed, clip=1.0, **kw)
                for engine, fn in (("simulator", run_federation), ("flower", run_flower_federation)):
                    f = fn(data, cfg, AttackConfig(**ATTACKS[a]))["final"]
                    asr = f["asr_edge"] if a.startswith("edgecase") else f["asr_trigger"]
                    rows.append(dict(seed=seed, attack=a, defense=d, engine=engine, acc=f["acc"], nll=f["nll"], asr=asr))
                    print(f"[flower] seed={seed} {a:20s} {d:8s} {engine:9s} acc={f['acc']:.3f} asr={asr:.3f}", flush=True)
    write_csv(out, rows)
    print(f"[flower] done in {time.time() - t0:.0f}s -> {out}")
    return rows
