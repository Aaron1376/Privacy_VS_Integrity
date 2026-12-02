# Privacy versus Integrity in Federated Keyboard Learning

**A governance audit and threat map, with runnable offline probes.**
Authors: Aaron Sam and Joey Manivong (M.S. in Artificial Intelligence, San José State University).
Course project, Track A: Governance Audit and Threat Mapping.

## What this is
Cross-device federated learning (FL) is how phone keyboards learn next-word prediction without uploading what you type. It is one of the best-documented privacy-preserving ML deployments, which makes it a good audit target. This repository audits that architecture class and tests the central claim of the project:

> **Secure aggregation (a privacy control) and server-side update inspection (an integrity control) are in structural tension.** Hiding individual updates from the server protects users, and also removes the server's ability to spot a malicious update.

This repository holds the **evidence** for the audit (`src/`, `tests/`, `results/`). Everything is offline and synthetic. No real device, user data, or live system is touched, and the findings are about an architecture class and the published literature, not about any company's product.

## Quick start
```bash
python3 -m pip install -r requirements.txt && python3 -m pip install -e .
make test        # 42 unit tests, ~10 s (the 2 Flower tests are skipped without flwr)
make smoke       # end-to-end check of all three probes, ~20 s
make quick       # 2 seeds, a few minutes on a laptop CPU -> results/quick
make full        # 5 seeds (results/preliminary used 3), a few hours on a laptop CPU
# also: python3 scripts/run_dose.py, scripts/summarize.py, scripts/build_register.py
```
Outputs (CSVs and PNG figures) go to `results/`. Fixed seeds make runs repeatable on the same library versions.

**Windows (no `make`):** use `python` instead of `python3` (on Windows `python3` may open the Microsoft Store) and run the commands directly:
```powershell
python -m pip install -r requirements.txt; python -m pip install -e .
python -m pytest -q                                              # make test
python scripts/run_all.py --scale smoke --out results/scratch    # make smoke
python scripts/run_all.py --scale quick --out results/quick      # make quick
python scripts/run_all.py --scale full --out results/full        # make full
```
Or keep using `make` with `make PY=python <target>` if you have it installed (for example through Git for Windows SDK or Chocolatey).

## Layout
| Path | Contents |
|---|---|
| `src/pvi/` | Simulator: synthetic non-IID data, LSTM model, FedAvg with clipping, DP noise and secure-aggregation visibility, attacks, defenses, metrics, accounting |
| `src/pvi/probes/` | The three main probes plus the follow-up probes (scaling and DBA in `backdoor.py`, `realism.py`, `gate.py`, `malicious_server.py`, `flower_check.py`) |
| `tests/` | Unit tests, including the rho-to-epsilon conversion check |
| `scripts/` | `run_all.py` (all three probes), `run_dose.py` (backdoor dose-response), `run_extra.py` (follow-up probes), `get_shakespeare.py` (LEAF Shakespeare download), `summarize.py` (tables in `summary.md`), `make_figures.py`, `build_register.py` (risk register and heatmap) |
| `docs/` | Audit documents: architecture, adversary model, attack paths, control stack, probe design, risk scales, risk register (`risk_register.csv` is the input to `build_register.py`), hypothesis outcomes, evidence inventory, references, timeline |
| `results/v2/` | Committed CSVs, tables (`summary.md`) and figures from the 5-seed run with the corrected backdoor baseline, subsampled DP accounting and shared-secret canaries. This is the run reported in the audit |
| `results/v2_shakespeare/` | The backdoor sweep (5 seeds), tension probe (5 seeds) and a reduced canary probe (3 seeds; one user x 32 copies and 16 users x 8 copies) on the LEAF Shakespeare partition, to check the synthetic trends on real text |
| `results/preliminary/` | First 3-seed run, kept for comparison (target token 5, conservative accounting only, normal-approximation intervals) |

## The three probes
1. **Backdoor sweep** (`probes/backdoor.py`): trigger and edge-case backdoors against open, clipped, DP, secure-aggregation and inspecting defenses.
2. **Canary exposure** (`probes/canary.py`): memorization of a planted random sequence versus DP noise.
3. **Secagg versus inspection** (`probes/tension.py`): detection AUC when updates are visible, against membership-inference AUC from the same visibility.

Follow-up probes run with `scripts/run_extra.py --only <name>`: `scaling`, `dba`, `gate`, `schedules`, `malserver` (inconsistent-model attack) and `flower` (Flower cross-check).

## Honest scope
Bracketed numbers such as [9] refer to `docs/references.md`.

* **Surrogate system.** A ~30k-parameter LSTM on synthetic Markov-chain text, with 30 clients for the integrity probes and 400 (100 per round) for the canary probe. Effect sizes do not transfer to production. The direction of each comparison is the claim; intervals are percentile-bootstrap over seeds and are wide with so few seeds.
* **Secure aggregation is modeled by visibility,** not implemented cryptographically.
* **DP accounting** is reported two ways: conservative (rho = T / (2 z^2), no subsampling credit) and subsampled (RDP accountant [34], [35] with sampling rate q, a Poisson approximation of the fixed-size cohort). The canary probe adds noise levels that hit the published Gboard eps of about 15.6 and 5.6. Real deployments use DP-FTRL [9], [10].
* **Malicious server.** `probes/malicious_server.py` simulates the inconsistent-model attack [26] with an inert model (all weights zero except the output bias) and a client-side model-consistency check. The split broadcast is modeled, not a real network protocol, and the check assumes clients can compare model hashes (for example through a public log). Gradient inversion is still not simulated.
* **Flower.** The abstract names Flower. The main probes use the in-repo simulator because it can model secagg visibility and robust aggregation rules directly. `src/pvi/flower_adapter.py` runs the same model, clients and attacks through Flower's own server loop, `FedAvg` and `DifferentialPrivacyServerSideFixedClipping`, and `probes/flower_check.py` reruns the open, clipped and clipped+DP backdoor conditions on both engines as a cross-check (`pip install flwr`; the Flower tests are skipped without it).
* **Data.** Synthetic by default. `python scripts/get_shakespeare.py` downloads the LEAF Shakespeare partition [30] (TensorFlow Federated packaging, one client per speaking role) into the ignored `data/` folder; then pass `--data shakespeare` to `run_all.py` or `run_extra.py` (needs `pip install h5py`). The proposal also named a Reddit comment corpus; it is not used because its download hosts (Google Drive, pushshift, Hugging Face) were not reachable from the environments used.

## Reproducing the headline numbers
`make full`, `python scripts/run_dose.py --scale full --out results/full/backdoor_dose.csv` and `python scripts/run_extra.py --scale full --out results/full` (scaling, DBA, release gate, schedules, malicious server, and the Flower cross-check if `flwr` is installed) regenerate `results/full/`, which should match the committed `results/v2/` (same seeds, same code). `results/v2` was produced by running each probe and seed in a separate process and concatenating the per-seed CSVs in seed order; every run is seeded per seed, so the rows should match a sequential run on the same library versions. Then `python scripts/summarize.py --dir results/full` and `python scripts/make_figures.py --in results/full --out results/full` build the tables and figures.

## License
MIT. See `LICENSE`.
