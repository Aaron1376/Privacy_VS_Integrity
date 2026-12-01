"""Release-gate scan: can the operator find a backdoor in the released model when secagg hides updates?"""

from __future__ import annotations

from ..fl import AttackConfig, run_federation
from ..metrics import auc
from ..release_gate import reference_vector, scan
from ..scale import SCALES
from .backdoor import DEFENSES
from .common import base_cfg, data_for, write_csv

ATTACKS = {
    "none": dict(kind="none"),
    "trigger": dict(kind="replacement", frac_clients=0.1),
    "edgecase": dict(kind="edgecase", frac_clients=0.1, norm_match=True),
    "dba": dict(kind="dba", frac_clients=0.1),
}


def run(scale: str = "full", out: str = "results/full/release_gate.csv", seeds=None, defenses=("clip", "secagg_bounded")):
    rows = []
    for seed in seeds if seeds is not None else SCALES[scale]["seeds"]:
        data = data_for(scale, seed)
        ref = reference_vector(data, seed)
        for d in defenses:
            for name, kw in ATTACKS.items():
                res = run_federation(data, base_cfg(scale, seed, clip=1.0, **DEFENSES[d]), AttackConfig(**kw))
                s = scan(data, res["vec"], ref)
                f = res["final"]
                asr = f["asr_edge"] if name == "edgecase" else f["asr_trigger"]
                rows.append(dict(seed=seed, defense=d, attack=name, asr=asr, score=s["score"], flagged=s["flagged"],
                                 token=s["token"], output=s["output"], target=data.target,
                                 target_found=s["output"] == data.target))
                print(f"[gate] seed={seed} {d:14s} {name:8s} asr={asr:.2f} score={s['score']:.2f} "
                      f"flag={s['flagged']} {s['token']}->{s['output']} (target {data.target})", flush=True)
    write_csv(out, rows)
    return rows


def summarize(rows) -> dict:
    """AUC of the scan score (attacked vs clean) per defense."""
    out = {}
    for d in dict.fromkeys(r["defense"] for r in rows):
        rs = [r for r in rows if r["defense"] == d]
        out[d] = auc([float(r["score"]) for r in rs], [int(r["attack"] != "none") for r in rs])
    return out
