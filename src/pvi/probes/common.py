import csv
import os
from pathlib import Path

from .. import scale as scales
from ..data import load_shakespeare, make_synthetic
from ..fl import FLConfig
from ..scale import SCALES


def make_data(seed: int, n_clients: int, seqs_per_client: int):
    """Synthetic or LEAF Shakespeare data, depending on ``scale.DATASET``."""
    if scales.DATASET == "shakespeare":
        return load_shakespeare(seed=seed, n_clients=n_clients, seqs_per_client=seqs_per_client)
    if scales.DATASET != "synthetic":
        raise ValueError(f"unknown dataset {scales.DATASET!r}")
    return make_synthetic(seed=seed, n_clients=n_clients, seqs_per_client=seqs_per_client)


def data_for(scale: str, seed: int):
    s = SCALES[scale]
    return make_data(seed, s["n_clients"], s["seqs_per_client"])


def base_cfg(scale: str, seed: int, **over) -> FLConfig:
    s = SCALES[scale]
    kw = dict(
        rounds=s["rounds"], clients_per_round=s["clients_per_round"], eval_every=s["eval_every"], seed=seed
    )
    kw.update(over)
    return FLConfig(**kw)


def write_csv(path, rows: list):
    Path(os.path.dirname(path)).mkdir(parents=True, exist_ok=True)
    if not rows:
        return
    keys = []
    for r in rows:
        for k in r:
            if k not in keys:
                keys.append(k)
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
