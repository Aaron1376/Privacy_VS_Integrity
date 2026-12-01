"""Turn probe CSVs into figures. Safe to run on partial results."""
import argparse
import csv
import os
import sys
from collections import defaultdict

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

from pvi.metrics import mean_ci  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--in", dest="inp", default="results/v2")
ap.add_argument("--out", default="results/v2")
a = ap.parse_args()


def load(name):
    p = os.path.join(a.inp, name)
    if not os.path.exists(p):
        return []
    with open(p) as f:
        return list(csv.DictReader(f))


def group(rows, keys, val):
    g = defaultdict(list)
    for r in rows:
        try:
            g[tuple(r[k] for k in keys)].append(float(r[val]))
        except (ValueError, KeyError):
            pass
    return g


rows = load("backdoor_sweep.csv")
if rows:
    attacks = [x for x in dict.fromkeys(r["attack"] for r in rows) if x != "none"]
    defs = list(dict.fromkeys(r["defense"] for r in rows))
    fig, axes = plt.subplots(1, len(attacks), figsize=(4.2 * len(attacks), 3.8), sharey=True, squeeze=False)
    for ax, atk in zip(axes[0], attacks):
        g = group([r for r in rows if r["attack"] == atk], ["defense"], "asr")
        xs = [d for d in defs if (d,) in g]
        stats = [mean_ci(g[(d,)]) for d in xs]
        ax.bar(range(len(xs)), [s[0] for s in stats], yerr=[s[1] for s in stats], color="#4C78A8", capsize=2)
        ax.set_xticks(range(len(xs)))
        ax.set_xticklabels(xs, rotation=60, ha="right", fontsize=7)
        ax.set_title(atk, fontsize=9)
        ax.set_ylim(0, 1.05)
    axes[0][0].set_ylabel("Backdoor success rate")
    fig.suptitle("Backdoor success by control (mean, 95% CI over seeds)", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_backdoor_asr.png"), dpi=160)
    plt.close(fig)

rows = load("canary_exposure.csv")
if rows:
    fig, ax = plt.subplots(figsize=(5, 3.6))
    zs = sorted({float(r["noise_multiplier"]) for r in rows})
    for holders, rep in sorted({(int(r.get("holders") or 1), int(r["repeats"])) for r in rows}):
        sel = [r for r in rows if int(r.get("holders") or 1) == holders and int(r["repeats"]) == rep]
        g = group(sel, ["noise_multiplier"], "exposure")
        ys = [mean_ci(g.get((str(z),), []))[0] for z in zs]
        style = "-" if holders == 1 else "--"
        ax.plot(range(len(zs)), ys, style, marker="o", label=f"{holders} user{'s' if holders > 1 else ''} x {rep} copies")
    ax.set_xticks(range(len(zs)))
    eps_by_z = {float(r["noise_multiplier"]): float(r.get("epsilon_subsampled") or "nan") for r in rows}
    ax.set_xticklabels([f"{z:.2g}" + ("" if eps_by_z[z] == float("inf") else f"\neps={eps_by_z[z]:.1f}") for z in zs], fontsize=7)
    ax.set_xlabel("DP noise multiplier z (subsampled eps at delta=1e-10)")
    ax.set_ylabel("Canary exposure (bits)")
    ax.legend(fontsize=8)
    ax.set_title("Memorization vs DP noise", fontsize=10)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_canary_exposure.png"), dpi=160)
    plt.close(fig)

rows = load("tension.csv")
if rows:
    det = [r for r in rows if r["probe"] == "detect"]
    mem = [r for r in rows if r["probe"] == "membership"]
    fig, axes = plt.subplots(1, 2, figsize=(9.5, 3.8))
    if det:
        combos = list(dict.fromkeys((r["setting"], r["attack"]) for r in det))
        for off, key, col in [(-0.2, "auc_norm", "#4C78A8"), (0.2, "auc_cosine", "#F58518")]:
            vals = [mean_ci([float(r[key]) for r in det if (r["setting"], r["attack"]) == c])[0] for c in combos]
            axes[0].bar([i + off for i in range(len(combos))], vals, width=0.4, label=key.replace("auc_", ""), color=col)
        axes[0].set_xticks(range(len(combos)))
        axes[0].set_xticklabels([f"{c[1].replace('_', chr(10))}\n({c[0]})" for c in combos], fontsize=6)
        axes[0].axhline(0.5, ls="--", c="gray", lw=0.8)
        axes[0].set_ylim(0, 1.05)
        axes[0].set_ylabel("AUC")
        axes[0].set_title("Integrity: can a server that sees updates spot attackers?", fontsize=8)
        axes[0].legend(fontsize=7)
    if mem:
        reps = sorted({int(r["canary_repeats"]) for r in mem})
        keys = [("auc_single_update", "single visible update", "#E45756"),
                ("auc_aggregate", "aggregate (secagg)", "#54A24B"),
                ("auc_aggregate_dp_z1", "aggregate + DP z=1", "#4C78A8")]
        for j, (k, lab, col) in enumerate(keys):
            vals = [mean_ci([float(r[k]) for r in mem if int(r["canary_repeats"]) == rep])[0] for rep in reps]
            axes[1].bar([i + (j - 1) * 0.27 for i in range(len(reps))], vals, width=0.27, label=lab, color=col)
        axes[1].set_xticks(range(len(reps)))
        axes[1].set_xticklabels([f"{r} canary copies" for r in reps], fontsize=7)
        axes[1].axhline(0.5, ls="--", c="gray", lw=0.8)
        axes[1].set_ylim(0, 1.05)
        axes[1].set_title("Privacy: membership-inference AUC", fontsize=8)
        axes[1].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_tension.png"), dpi=160)
    plt.close(fig)
rows = load("backdoor_dose.csv")
if rows:
    fig, axes = plt.subplots(1, 2, figsize=(8.4, 3.6), sharey=True)
    for ax, d in zip(axes, ["clip", "clip_dp"]):
        for atk, col in [("trigger_boost", "#E45756"), ("edgecase_normmatch", "#4C78A8")]:
            ks = sorted({int(r["n_malicious"]) for r in rows})
            ys, cs = [], []
            for k in ks:
                v = [float(r["asr"]) for r in rows if r["defense"] == d and r["attack"] == atk and int(r["n_malicious"]) == k]
                m, c = mean_ci(v)
                ys.append(m)
                cs.append(c)
            ax.errorbar(ks, ys, yerr=cs, marker="o", capsize=2, label=atk, color=col)
        ax.set_title(f"control: {d}", fontsize=9)
        ax.set_xlabel("malicious clients (of 30)")
        ax.set_xticks(ks)
        ax.set_ylim(-0.02, 1.05)
    axes[0].set_ylabel("Backdoor success rate")
    axes[0].legend(fontsize=7)
    fig.suptitle("Dose-response (k=0 is the clean baseline; population of 30 clients)", fontsize=8)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_dose_response.png"), dpi=160)
    plt.close(fig)
rows = load("backdoor_scaling.csv")
if rows:
    import math

    fig, axes = plt.subplots(1, 2, figsize=(9, 3.4))
    clean = {(r["seed"], r["defense"]): float(r["nll"]) for r in rows if r["boost"] == "0"}
    boosts = sorted({int(r["boost"]) for r in rows if r["boost"] != "0"})
    for d in dict.fromkeys(r["defense"] for r in rows):
        asr, ppl = [], []
        for b in boosts:
            rs = [r for r in rows if r["defense"] == d and int(r["boost"]) == b]
            asr.append(mean_ci([float(r["asr"]) for r in rs])[0])
            ppl.append(100 * mean_ci([math.exp(float(r["nll"]) - clean[(r["seed"], d)]) - 1 for r in rs])[0])
        axes[0].plot(boosts, asr, marker="o", label=d)
        axes[1].plot(boosts, ppl, marker="o", label=d)
    for ax in axes:
        ax.set_xscale("log", base=2)
        ax.set_xticks(boosts)
        ax.set_xticklabels([str(b) for b in boosts])
        ax.set_xlabel("attacker update boost")
    axes[0].set_ylabel("Backdoor success rate")
    axes[0].set_ylim(-0.02, 1.05)
    axes[1].set_ylabel("Perplexity change vs clean (%)")
    axes[1].axhline(2, color="gray", ls="--", lw=0.8)
    axes[0].legend(fontsize=8)
    fig.suptitle("Update scaling: strength versus stealth (dashed line: 2% perplexity)", fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_scaling.png"), dpi=160)
    plt.close(fig)

rows = load("attack_schedules.csv")
if rows:
    attacks = list(dict.fromkeys(r["attack"] for r in rows))
    ctrls = list(dict.fromkeys(r["defense"] for r in rows))
    fig, axes = plt.subplots(len(attacks), len(ctrls), figsize=(4 * len(ctrls), 2.8 * len(attacks)), sharey=True, squeeze=False)
    for i, atk in enumerate(attacks):
        for j, d in enumerate(ctrls):
            ax = axes[i][j]
            for sched in dict.fromkeys(r["schedule"] for r in rows):
                sel = [r for r in rows if (r["attack"], r["defense"], r["schedule"]) == (atk, d, sched)]
                rs = sorted({int(r["round"]) for r in sel})
                ax.plot(rs, [mean_ci([float(r["asr"]) for r in sel if int(r["round"]) == x])[0] for x in rs], marker=".", label=sched)
            ax.set_title(f"{atk}, control: {d}", fontsize=9)
            ax.set_ylim(-0.02, 1.05)
            ax.set_xlabel("round")
        axes[i][0].set_ylabel("Backdoor success rate")
    axes[0][0].legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_attack_schedules.png"), dpi=160)
    plt.close(fig)

rows = load("malicious_server.csv")
if rows:
    keys = [("auc_honest", "honest secagg", "#54A24B"), ("auc_inconsistent", "inconsistent models", "#E45756"),
            ("auc_inconsistent_ddp_z1", "inconsistent + distributed DP z=1", "#4C78A8"),
            ("auc_inconsistent_checked", "inconsistent + consistency check", "#9D755D")]
    reps = list(dict.fromkeys(r["canary_repeats"] for r in rows))
    fig, ax = plt.subplots(figsize=(6.4, 3.4))
    w = 0.8 / len(keys)
    for i, (k, lab, col) in enumerate(keys):
        ms = [mean_ci([float(r[k]) for r in rows if r["canary_repeats"] == rep]) for rep in reps]
        x = [j + (i - (len(keys) - 1) / 2) * w for j in range(len(reps))]
        ax.bar(x, [m[0] for m in ms], w, yerr=[m[1] for m in ms], color=col, label=lab, capsize=2)
    ax.axhline(0.5, color="grey", ls="--", lw=0.8)
    ax.set_xticks(range(len(reps)), [f"{r} copies" for r in reps])
    ax.set_ylabel("Membership AUC (canary holder)")
    ax.set_ylim(0, 1.32)
    ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.set_title("Malicious server: isolating one client through secure aggregation", fontsize=9)
    ax.legend(fontsize=7, loc="upper center", ncol=2)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_malicious_server.png"), dpi=160)
    plt.close(fig)

rows = load("flower_check.csv")
if rows:
    conds = list(dict.fromkeys((r["attack"], r["defense"]) for r in rows if r["attack"] != "none"))
    fig, ax = plt.subplots(figsize=(6.4, 3.2))
    w = 0.38
    for i, (eng, col) in enumerate([("simulator", "#4C78A8"), ("flower", "#F58518")]):
        ms = [mean_ci([float(r["asr"]) for r in rows if (r["attack"], r["defense"], r["engine"]) == (*c, eng)]) for c in conds]
        x = [j + (i - 0.5) * w for j in range(len(conds))]
        ax.bar(x, [m[0] for m in ms], w, yerr=[m[1] for m in ms], color=col, label=eng, capsize=2)
    short = {"trigger_naive": "trigger", "edgecase_normmatch": "edge-case"}
    ax.set_xticks(range(len(conds)), [f"{short.get(a, a)}\n{d}" for a, d in conds], fontsize=7)
    ax.set_ylabel("Backdoor success rate")
    ax.set_ylim(0, 1.05)
    ax.set_title("Flower versus the in-repo simulator, same conditions", fontsize=9)
    ax.legend(fontsize=7)
    fig.tight_layout()
    fig.savefig(os.path.join(a.out, "fig_flower_check.png"), dpi=160)
    plt.close(fig)

print("figures written to", a.out)
