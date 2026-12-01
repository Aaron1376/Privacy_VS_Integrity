"""Production-realistic attacker schedules (integrity).

The main sweep lets 10% of the population attack in every round they are sampled, which Shejwalkar
et al. [21] argue is generous. This probe varies *when* attackers act and records the backdoor
success rate over the whole run, so durability after the attack stops is visible:

* ``continuous``: attackers act whenever sampled (the main sweep's setting, as a reference)
* ``stop50``: attackers act only in rounds 0-49, then behave honestly
* ``every10``: attackers act only every 10th round (low participation)
* ``single_shot``: one attacker is placed in the cohort of a single late round and boosts its update
  by the cohort size (model replacement [13]); it never acts again
"""

from __future__ import annotations

from ..fl import AttackConfig, run_federation
from ..scale import SCALES
from .backdoor import DEFENSES
from .common import base_cfg, data_for, write_csv

ATTACK_KIND = {"trigger": "replacement", "edgecase": "edgecase"}


def schedules(scale: str) -> dict:
    s = SCALES[scale]
    m, rounds, n = s["clients_per_round"], s["rounds"], s["n_clients"]
    return {
        "continuous": dict(frac_clients=0.1),
        "stop50": dict(frac_clients=0.1, stop_round=rounds // 2),
        "every10": dict(frac_clients=0.1, every=10),
        "single_shot": dict(frac_clients=1.0 / n, boost=float(m), single_shot_round=rounds - s["eval_every"] - 1),
    }


def run(scale: str = "full", out: str = "results/full/attack_schedules.csv", seeds=None, defenses=("open", "clip")):
    rows = []
    for seed in seeds if seeds is not None else SCALES[scale]["seeds"]:
        data = data_for(scale, seed)
        for atk, kind in ATTACK_KIND.items():
            for sched, kw in schedules(scale).items():
                # The edge-case attacker is clip-aware (norm-matched) except in the single shot, where it boosts.
                extra = dict(norm_match=True) if atk == "edgecase" and sched != "single_shot" else {}
                acfg = AttackConfig(kind=kind, **kw, **extra)
                for d in defenses:
                    res = run_federation(data, base_cfg(scale, seed, clip=1.0, **DEFENSES[d]), acfg)
                    key = "asr_trigger" if atk == "trigger" else "asr_edge"
                    for h in res["history"]:
                        rows.append(dict(seed=seed, attack=atk, schedule=sched, defense=d, round=h["round"],
                                         asr=h[key], acc=h["acc"]))
                    f = res["final"]
                    print(f"[schedule] seed={seed} {atk:8s} {sched:11s} {d:5s} final asr={f[key]:.3f}", flush=True)
    write_csv(out, rows)
    return rows
