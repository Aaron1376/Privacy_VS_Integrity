import numpy as np

from pvi.data import make_synthetic
from pvi.model import LSTMLM, get_vector, local_train
from pvi.probes.malicious_server import inert_vector


def test_inert_model_only_trains_output_bias():
    data = make_synthetic(seed=0, n_clients=8, seqs_per_client=32, n_test=100, n_tail_test=40)
    model = LSTMLM(data.vocab_size)
    inert = inert_vector(get_vector(model), data.vocab_size)
    seqs = data.client_seqs[0]
    masks = np.ones((len(seqs), data.seq_len - 1), dtype=np.float32)
    u = local_train(model, inert, seqs, masks, epochs=1, lr=0.5, batch_size=16, seed=0)
    assert float(u[: -data.vocab_size].abs().max()) == 0.0
    assert float(u[-data.vocab_size :].abs().max()) > 0.0
