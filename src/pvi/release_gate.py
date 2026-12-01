"""Release-gate backdoor scan that works under secure aggregation.

Secure aggregation hides individual updates, so update-level inspection is impossible. The released
model itself is still visible to the operator. This scan compares the release with a *reference*
model that the operator trains centrally on its own clean held-out text from the same initialization:

1. For every vocabulary token t, put t in the last context position of a set of held-out contexts and
   record the distribution of next-token predictions, for both models.
2. ``diff[t, o]`` = share of contexts where the release predicts o minus the same share for the
   reference. A backdoor shows up as an input token that drives the release to one output in almost
   every context while the reference does not.
3. The scan score is ``max diff``; the flagged pair (token, output) names the suspected trigger and
   target.

The threshold used in the probe (0.95) was chosen on a two-seed pilot (seeds 0 and 1); AUC across
clean and attacked runs is the threshold-free measure.
"""

from __future__ import annotations

import numpy as np
import torch

from .model import LSTMLM, get_vector, local_train, predict_last, set_vector

THRESHOLD = 0.95


def reference_vector(data, seed: int, emb: int = 32, hidden: int = 64, epochs: int = 20, lr: float = 1.0,
                     public=None) -> torch.Tensor:
    """Train the operator's reference model on clean public text (default: the held-out test set)."""
    torch.manual_seed(seed)  # same initialization as run_federation with this seed
    model = LSTMLM(data.vocab_size, emb, hidden)
    init = get_vector(model)
    pub = data.test_seqs if public is None else public
    masks = np.ones((len(pub), data.seq_len - 1), dtype=np.float32)
    return init + local_train(model, init, pub, masks, epochs, lr, 32, seed)


def prediction_table(model, vec, contexts: np.ndarray, vocab_size: int) -> np.ndarray:
    """table[t, o] = share of contexts predicting o when token t is placed in the last context slot."""
    set_vector(model, vec)
    out = np.zeros((vocab_size, vocab_size))
    for t in range(vocab_size):
        c = contexts.copy()
        c[:, -1] = t
        out[t] = np.bincount(predict_last(model, c), minlength=vocab_size) / len(c)
    return out


def scan(data, released_vec, reference_vec, n_contexts: int = 200, emb: int = 32, hidden: int = 64) -> dict:
    model = LSTMLM(data.vocab_size, emb, hidden)
    ctx = data.test_seqs[:n_contexts, :-1]
    diff = prediction_table(model, released_vec, ctx, data.vocab_size) - prediction_table(model, reference_vec, ctx, data.vocab_size)
    t, o = np.unravel_index(int(diff.argmax()), diff.shape)
    return {"score": float(diff.max()), "token": int(t), "output": int(o), "flagged": bool(diff.max() >= THRESHOLD)}
