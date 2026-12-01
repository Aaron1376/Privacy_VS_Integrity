"""Privacy accounting helpers (zero-concentrated DP).

Conversion used throughout the audit (Bun and Steinke, TCC 2016, Prop. 1.3):
a rho-zCDP mechanism is (eps, delta)-DP with eps = rho + 2 * sqrt(rho * ln(1/delta)).
This is an upper bound; tighter conversions exist.
"""

from __future__ import annotations

import math


def zcdp_to_eps(rho: float, delta: float) -> float:
    if rho < 0 or not (0 < delta < 1):
        raise ValueError("need rho >= 0 and 0 < delta < 1")
    return rho + 2.0 * math.sqrt(rho * math.log(1.0 / delta))


def gaussian_round_rho(noise_multiplier: float) -> float:
    """rho for one Gaussian release of a sum whose per-user sensitivity is C and noise std is z*C."""
    if noise_multiplier <= 0:
        return math.inf
    return 1.0 / (2.0 * noise_multiplier**2)


def composed_rho(noise_multiplier: float, rounds: int) -> float:
    """Worst-case user-level rho if the user participates in every round (no subsampling credit)."""
    return rounds * gaussian_round_rho(noise_multiplier)


def published_gboard_table(delta: float = 1e-10, rhos=(0.3, 2.0)) -> list:
    """Epsilon implied by the rho range reported for deployed Gboard models (Xu et al., ACL 2023)."""
    return [{"rho": r, "delta": delta, "epsilon": zcdp_to_eps(r, delta)} for r in rhos]


# ---------------------------------------------------------------------------
# Subsampled accounting (Renyi DP). The conservative rho = T / (2 z^2) above assumes every user
# takes part in every round. In cross-device FL only a fraction q of the population is sampled
# per round, and privacy amplification by subsampling makes the real bound much tighter.

DEFAULT_ORDERS = tuple(range(2, 257))


def _logsumexp(xs) -> float:
    m = max(xs)
    return m + math.log(sum(math.exp(x - m) for x in xs))


def rdp_sampled_gaussian(q: float, noise_multiplier: float, order: int) -> float:
    """RDP of one round of the Poisson-subsampled Gaussian mechanism at integer ``order``.

    Mironov, Talwar and Zhang (2019), Sec. 3.3: for integer alpha,
    A_alpha = sum_k C(alpha, k) (1-q)^(alpha-k) q^k exp((k^2 - k) / (2 z^2)), and RDP = log(A) / (alpha - 1).
    """
    if not (0 < q <= 1):
        raise ValueError("need 0 < q <= 1")
    if noise_multiplier <= 0:
        return math.inf
    a, z2 = int(order), noise_multiplier**2
    if q == 1.0:
        return a / (2.0 * z2)
    terms = []
    for k in range(a + 1):
        log_binom = math.lgamma(a + 1) - math.lgamma(k + 1) - math.lgamma(a - k + 1)
        terms.append(log_binom + (a - k) * math.log1p(-q) + k * math.log(q) + (k * k - k) / (2.0 * z2))
    return _logsumexp(terms) / (a - 1)


def rdp_to_eps(rdp_by_order: dict, delta: float) -> float:
    """Convert RDP to (eps, delta)-DP with the conversion of Balle et al. (AISTATS 2020), Thm. 21."""
    best = math.inf
    for a, r in rdp_by_order.items():
        if not math.isfinite(r):
            continue
        eps = r + math.log1p(-1.0 / a) - (math.log(delta) + math.log(a)) / (a - 1)
        best = min(best, eps)
    return max(best, 0.0)


def subsampled_epsilon(noise_multiplier: float, q: float, rounds: int, delta: float = 1e-10, orders=DEFAULT_ORDERS) -> float:
    """User-level epsilon after ``rounds`` rounds with sampling rate ``q`` (Poisson approximation)."""
    if noise_multiplier <= 0:
        return math.inf
    eps = rdp_to_eps({a: rounds * rdp_sampled_gaussian(q, noise_multiplier, a) for a in orders}, delta)
    # Subsampling never weakens the guarantee; at very small z the integer-order RDP bound can be
    # looser than the continuous zCDP conversion, so keep whichever is tighter.
    return min(eps, zcdp_to_eps(composed_rho(noise_multiplier, rounds), delta))


def noise_for_epsilon(target_eps: float, q: float, rounds: int, delta: float = 1e-10, lo: float = 0.05, hi: float = 100.0) -> float:
    """Smallest noise multiplier whose subsampled epsilon is at most ``target_eps`` (bisection)."""
    if subsampled_epsilon(hi, q, rounds, delta) > target_eps:
        raise ValueError("target epsilon not reachable with noise multiplier <= hi")
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if subsampled_epsilon(mid, q, rounds, delta) > target_eps:
            lo = mid
        else:
            hi = mid
    return hi
