"""Summarize probe CSVs into baseline-adjusted tables (CSV + Markdown) for the report."""
import argparse
import csv
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import math  # noqa: E402

from pvi.metrics import bootstrap_ci, mean_ci  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--dir", default="results/v2")
a = ap.parse_args()


def load(name):
    p = os.path.join(a.dir, name)
    return list(csv.DictReader(open(p))) if os.path.exists(p) else []


def f(x):
    try:
        return float(x)
    except (TypeError, ValueError):
        return float("nan")


def ci(x, nd=2):
    m, lo, hi = bootstrap_ci(x)
    return "n/a" if m != m else f"{m:.{nd}f} [{lo:.{nd}f}, {hi:.{nd}f}]"


md = ["Intervals are 95% percentile-bootstrap intervals over seeds, shown as mean [lo, hi].\n"]
rows = load("backdoor_sweep.csv")
if rows:
    metric = lambda atk: "asr_trigger" if atk.startswith("trigger") else "asr_edge"
    clean = defaultdict(dict)  # seed -> defense -> {trigger, edge}
    for r in rows:
        if r["attack"] == "none":
            clean[r["seed"]][r["defense"]] = {"asr_trigger": f(r["asr_trigger"]), "asr_edge": f(r["asr_edge"]), "acc": f(r["acc"]), "nll": f(r["nll"])}

    def baseline(seed, defense, key):
        d = clean[seed]
        if defense in d:
            return d[defense][key]
        vals = [v[key] for v in d.values()]
        return sum(vals) / len(vals)

    out, groups = [], defaultdict(list)
    for r in rows:
        if r["attack"] == "none":
            continue
        k = metric(r["attack"])
        base = baseline(r["seed"], r["defense"], k)
        groups[(r["attack"], r["defense"])].append((r, f(r[k]), max(0.0, f(r[k]) - base), baseline(r["seed"], r["defense"], "acc"), base, baseline(r["seed"], r["defense"], "nll")))
    for (atk, d), items in groups.items():
        asr_m, asr_ci = mean_ci([i[1] for i in items])
        ex_m, ex_ci = mean_ci([i[2] for i in items])
        acc_m, _ = mean_ci([f(i[0]["acc"]) for i in items])
        clean_acc = mean_ci([i[3] for i in items])[0]
        clean_asr = mean_ci([i[4] for i in items])[0]
        ppl = math.exp(mean_ci([f(i[0]["nll"]) for i in items])[0])
        clean_ppl = math.exp(mean_ci([i[5] for i in items])[0])
        ex_lo, ex_hi = bootstrap_ci([i[2] for i in items])[1:]
        rec = mean_ci([f(i[0]["recall"]) for i in items])[0]
        fpr = mean_ci([f(i[0]["fpr"]) for i in items])[0]
        eps = f(items[0][0]["epsilon"])
        out.append(dict(attack=atk, defense=d, n_seeds=len(items), asr=asr_m, asr_ci=asr_ci, excess_asr=ex_m,
                        excess_ci=ex_ci, excess_lo=ex_lo, excess_hi=ex_hi, clean_asr=clean_asr,
                        perplexity=ppl, clean_perplexity=clean_ppl, ppl_change=ppl / clean_ppl - 1, acc=acc_m, clean_acc=clean_acc, recall=rec, fpr=fpr, epsilon=eps))
    with open(os.path.join(a.dir, "summary_backdoor.csv"), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0]))
        w.writeheader()
        w.writerows(out)
    n_seeds = len({r["seed"] for r in rows})
    md.append(f"### Backdoor sweep ({n_seeds} seeds; excess ASR = ASR minus the clean run's rate for the same seed and defense)\n")
    md.append("Perplexity change is relative to the clean run under the same defense (stealth: small change means routine evaluation would not notice).\n")
    md.append("| Attack | Control | Clean ASR | Excess ASR [95% CI] | Main acc | Perplexity (change) | Detect recall | FPR |")
    md.append("|---|---|---|---|---|---|---|---|")
    for o in out:
        rec = "n/a" if o["recall"] != o["recall"] else f"{o['recall']:.2f}"
        fp = "n/a" if o["fpr"] != o["fpr"] else f"{o['fpr']:.2f}"
        md.append(f"| {o['attack']} | {o['defense']} | {o['clean_asr']:.2f} | {o['excess_asr']:.2f} [{o['excess_lo']:.2f}, {o['excess_hi']:.2f}] | {o['acc']:.3f} | {o['perplexity']:.2f} ({o['ppl_change']:+.1%}) | {rec} | {fp} |")

rows = load("canary_exposure.csv")
if rows:
    g = defaultdict(list)
    for r in rows:
        g[(int(r.get("holders") or 1), int(r["repeats"]), float(r["noise_multiplier"]))].append(r)
    md.append("\n### Canary exposure (bits; ceiling log2(candidates + 1), about 16.6 for 100,000 candidates)\n")
    md.append("eps at delta=1e-10. Conservative: no subsampling credit. Subsampled: RDP accountant with sampling rate q.\n")
    md.append("| Holders | Copies each | z | eps (conservative) | eps (subsampled) | Exposure [95% CI] | Main acc |")
    md.append("|---|---|---|---|---|---|---|")
    fmt = lambda e: "inf" if e == float("inf") else (f"{e:.1f}" if e < 100 else f"{e:.0f}")
    for (holders, rep, z), rs in sorted(g.items()):
        ex = ci([f(r["exposure"]) for r in rs])
        acc = mean_ci([f(r["acc"]) for r in rs])[0]
        eps = f(rs[0]["epsilon"])
        eps_s = f(rs[0].get("epsilon_subsampled", "nan"))
        md.append(f"| {holders} | {rep} | {z:.2f} | {fmt(eps)} | {fmt(eps_s)} | {ex} | {acc:.3f} |")

rows = load("tension.csv")
if rows:
    det = [r for r in rows if r["probe"] == "detect"]
    mem = [r for r in rows if r["probe"] == "membership"]
    md.append("\n### Detection AUC when the server can see updates\n")
    md.append("| Setting | Attack | Norm AUC | Cosine AUC |")
    md.append("|---|---|---|---|")
    for key in dict.fromkeys((r["setting"], r["attack"]) for r in det):
        rs = [r for r in det if (r["setting"], r["attack"]) == key]
        md.append(f"| {key[0]} | {key[1]} | {mean_ci([f(r['auc_norm']) for r in rs])[0]:.2f} | {mean_ci([f(r['auc_cosine']) for r in rs])[0]:.2f} |")
    md.append("\n### Membership-inference AUC for the canary client\n")
    md.append("| Canary copies | Single visible update | Aggregate (secagg) | Aggregate + DP (z=1) |")
    md.append("|---|---|---|---|")
    for rep in sorted({int(r["canary_repeats"]) for r in mem}):
        rs = [r for r in mem if int(r["canary_repeats"]) == rep]
        vals = [ci([f(r[k]) for r in rs]) for k in ("auc_single_update", "auc_aggregate", "auc_aggregate_dp_z1")]
        md.append(f"| {rep} | " + " | ".join(vals) + " |")

rows = load("backdoor_dose.csv")
if rows:
    g = defaultdict(list)
    for r in rows:
        g[(r["defense"], r["attack"], int(r["n_malicious"]))].append(r)
    pop = rows[0]["population"]
    md.append(f"\n### Dose-response: ASR versus number of malicious clients (population {pop})\n")
    md.append("| Control | Attack | k=0 (clean) | k=1 | k=2 | k=3 |")
    md.append("|---|---|---|---|---|---|")
    for d, atk in dict.fromkeys((k[0], k[1]) for k in g):
        cells = []
        for k in (0, 1, 2, 3):
            rs = g.get((d, atk, k), [])
            cells.append(ci([f(r["asr"]) for r in rs]) if rs else "-")
        md.append(f"| {d} | {atk} | " + " | ".join(cells) + " |")

rows = load("backdoor_scaling.csv")
if rows:
    md.append("\n### Update-scaling sweep: trigger attack, 10% of clients malicious\n")
    md.append("Perplexity change is against the clean run (boost 0) for the same defense and seed.\n")
    md.append("| Control | Boost | ASR [95% CI] | Perplexity change | Detect recall |")
    md.append("|---|---|---|---|---|")
    clean_nll = {(r["seed"], r["defense"]): f(r["nll"]) for r in rows if r["boost"] == "0"}
    for d in dict.fromkeys(r["defense"] for r in rows):
        for b in sorted({int(r["boost"]) for r in rows if r["boost"] != "0"}):
            rs = [r for r in rows if r["defense"] == d and int(r["boost"]) == b]
            dppl = mean_ci([math.exp(f(r["nll"]) - clean_nll[(r["seed"], d)]) - 1 for r in rs])[0]
            rec = mean_ci([f(r["recall"]) for r in rs])[0]
            md.append(f"| {d} | {b} | {ci([f(r['asr']) for r in rs])} | {dppl:+.1%} | {'n/a' if rec != rec else f'{rec:.2f}'} |")

rows = load("attack_schedules.csv")
if rows:
    md.append("\n### Attacker schedules: backdoor success over the run\n")
    md.append("stop50: attackers act in rounds 0-49 only. every10: attackers act every 10th round. single_shot: one boosted attacker in one late round.\n")
    rounds = sorted({int(r["round"]) for r in rows})
    show = [x for x in rounds if x in (rounds[len(rounds) // 2 - 1], rounds[len(rounds) // 2], rounds[-2], rounds[-1])]
    md.append("| Attack | Schedule | Control | " + " | ".join(f"round {x}" for x in show) + " |")
    md.append("|---|---|---|" + "---|" * len(show))
    for atk, sched, d in dict.fromkeys((r["attack"], r["schedule"], r["defense"]) for r in rows):
        cells = [ci([f(r["asr"]) for r in rows if (r["attack"], r["schedule"], r["defense"]) == (atk, sched, d) and int(r["round"]) == x]) for x in show]
        md.append(f"| {atk} | {sched} | {d} | " + " | ".join(cells) + " |")

rows = load("backdoor_dba.csv")
if rows:
    md.append("\n### Distributed trigger (DBA) versus a coalition sharing the full trigger\n")
    md.append("ASR is measured with the full two-token trigger. AUC: per-update detection signals computed from the updates the server sees.\n")
    md.append("| Attackers | Attack | Control | ASR [95% CI] | Detect recall | Norm AUC | Cosine AUC |")
    md.append("|---|---|---|---|---|---|---|")
    for k, atk, d in dict.fromkeys((r["n_malicious"], r["attack"], r["defense"]) for r in rows):
        rs = [r for r in rows if (r["n_malicious"], r["attack"], r["defense"]) == (k, atk, d)]
        m = lambda key: mean_ci([f(r[key]) for r in rs])[0]
        fm = lambda v: "n/a" if v != v else f"{v:.2f}"
        md.append(f"| {k} | {atk} | {d} | {ci([f(r['asr']) for r in rs])} | {fm(m('recall'))} | {fm(m('auc_norm'))} | {fm(m('auc_cosine'))} |")

rows = load("release_gate.csv")
if rows:
    from pvi.probes.gate import summarize as gate_auc  # noqa: E402

    aucs = gate_auc(rows)
    md.append("\n### Release-gate scan of the released model (works under secure aggregation)\n")
    md.append("Score = largest jump, for any input token, in the share of contexts predicting one output, against a reference model trained on clean held-out text. Flag at score >= 0.95 (threshold set on a 2-seed pilot).\n")
    md.append("| Control | Attack | ASR | Scan score [95% CI] | Flagged | Target identified | Scan AUC (all attacks vs clean) |")
    md.append("|---|---|---|---|---|---|---|")
    for d, atk in dict.fromkeys((r["defense"], r["attack"]) for r in rows):
        rs = [r for r in rows if (r["defense"], r["attack"]) == (d, atk)]
        fl = sum(r["flagged"] == "True" for r in rs)
        tf = "-" if atk == "none" else f"{sum(r['target_found'] == 'True' for r in rs)}/{len(rs)}"
        md.append(f"| {d} | {atk} | {mean_ci([f(r['asr']) for r in rs])[0]:.2f} | {ci([f(r['score']) for r in rs])} | {fl}/{len(rs)} | {tf} | {aucs[d]:.2f} |")

rows = load("malicious_server.csv")
if rows:
    md.append("\n### Malicious server: inconsistent models against secure aggregation (FL-4)\n")
    md.append("Membership AUC for the canary holder. Honest: the server sees the round mean under secagg. Inconsistent: the target gets the real model and the rest of the cohort an inert one, so the mean is the target's update alone. Distributed DP: clients add noise with total std z*C, z = 1. Checked: clients compare model hashes and abort a split round, leaving only honest rounds.\n")
    md.append("| Canary copies | Honest secagg | Inconsistent | Inconsistent + distributed DP | Inconsistent + consistency check | Split rounds detected | Isolation cosine |")
    md.append("|---|---|---|---|---|---|---|")
    for rep in dict.fromkeys(r["canary_repeats"] for r in rows):
        rs = [r for r in rows if r["canary_repeats"] == rep]
        cells = [ci([f(r[k]) for r in rs]) for k in ("auc_honest", "auc_inconsistent", "auc_inconsistent_ddp_z1", "auc_inconsistent_checked")]
        det = mean_ci([f(r["detection_rate"]) for r in rs])[0]
        iso = mean_ci([f(r["isolation_cos"]) for r in rs])[0]
        md.append(f"| {rep} | " + " | ".join(cells) + f" | {det:.0%} | {iso:.3f} |")

rows = load("flower_check.csv")
if rows:
    md.append("\n### Flower cross-check: the same conditions run through Flower's server loop and DP wrapper\n")
    md.append("ASR uses the trigger metric for none and trigger_naive and the edge-case metric for edgecase_normmatch. Both engines share data, model, client code and seeds; client sampling and noise draws differ.\n")
    md.append("| Attack | Control | Simulator ASR | Flower ASR | Simulator accuracy | Flower accuracy |")
    md.append("|---|---|---|---|---|---|")
    for atk, d in dict.fromkeys((r["attack"], r["defense"]) for r in rows):
        get = lambda e, k: ci([f(r[k]) for r in rows if (r["attack"], r["defense"], r["engine"]) == (atk, d, e)])
        md.append(f"| {atk} | {d} | {get('simulator', 'asr')} | {get('flower', 'asr')} | {get('simulator', 'acc')} | {get('flower', 'acc')} |")

open(os.path.join(a.dir, "summary.md"), "w").write("\n".join(md) + "\n")
print("\n".join(md))
