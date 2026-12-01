import numpy as np
import pytest
import torch

from pvi.data import make_synthetic
from pvi.fl import AttackConfig, FLConfig, run_federation


@pytest.fixture(scope="module")
def data():
    return make_synthetic(seed=0, n_clients=8, seqs_per_client=32, n_test=100, n_tail_test=40)


def test_flower_matches_simulator_without_attack(data):
    pytest.importorskip("flwr")
    from pvi.flower_adapter import run_flower_federation

    cfg = FLConfig(rounds=3, clients_per_round=4, eval_every=3, seed=0, use_clip=True, clip=1.0)
    f = run_flower_federation(data, cfg)["final"]
    s = run_federation(data, cfg)["final"]
    assert 0.0 <= f["acc"] <= 1.0 and np.isfinite(f["nll"])
    assert abs(f["nll"] - s["nll"]) < 0.5  # same model and training, different sampling order


def test_flower_runs_backdoor_attack(data):
    pytest.importorskip("flwr")
    from pvi.flower_adapter import run_flower_federation

    cfg = FLConfig(rounds=3, clients_per_round=4, eval_every=3, seed=0)
    res = run_flower_federation(data, cfg, AttackConfig(kind="replacement", frac_clients=0.25, boost=8.0))
    assert len(res["mal_clients"]) == 2 and torch.isfinite(res["vec"]).all()
