import math

import pytest

from pvi.privacy import (
    composed_rho,
    gaussian_round_rho,
    noise_for_epsilon,
    published_gboard_table,
    rdp_sampled_gaussian,
    subsampled_epsilon,
    zcdp_to_eps,
)


def test_gboard_rho_to_epsilon_matches_audit_numbers():
    eps = {r["rho"]: r["epsilon"] for r in published_gboard_table()}
    assert eps[0.3] == pytest.approx(5.56, abs=0.01)
    assert eps[2.0] == pytest.approx(15.57, abs=0.01)


def test_epsilon_monotone_in_rho_and_delta():
    assert zcdp_to_eps(0.1, 1e-10) < zcdp_to_eps(0.5, 1e-10)
    assert zcdp_to_eps(0.5, 1e-5) < zcdp_to_eps(0.5, 1e-10)


def test_rho_composition_and_zero_noise():
    assert gaussian_round_rho(1.0) == pytest.approx(0.5)
    assert composed_rho(2.0, 8) == pytest.approx(8 / 8)
    assert math.isinf(gaussian_round_rho(0.0))


def test_bad_inputs():
    with pytest.raises(ValueError):
        zcdp_to_eps(-1, 1e-5)
    with pytest.raises(ValueError):
        zcdp_to_eps(1, 1.5)


def test_rdp_without_subsampling_is_plain_gaussian():
    for a in (2, 5, 32):
        assert rdp_sampled_gaussian(1.0, 1.3, a) == pytest.approx(a / (2 * 1.3**2))


def test_subsampling_amplifies_and_never_hurts():
    for z in (0.3, 1.0, 3.0):
        full = zcdp_to_eps(composed_rho(z, 100), 1e-10)
        assert subsampled_epsilon(z, 1 / 3, 100) <= full
    assert subsampled_epsilon(2.0, 0.1, 100) < subsampled_epsilon(2.0, 0.5, 100)
    assert math.isinf(subsampled_epsilon(0.0, 0.1, 100))


def test_dp_sgd_reference_point():
    # Abadi et al. (2016) MNIST setting: q = 256/60000, z = 1.1, 60 epochs, delta = 1e-5. Published
    # RDP accountants report eps of about 2.6 to 2.9 here, depending on the RDP-to-DP conversion.
    eps = subsampled_epsilon(1.1, 256 / 60000, 60 * 60000 // 256, 1e-5)
    assert 2.4 < eps < 3.0


def test_noise_for_epsilon_hits_target():
    z = noise_for_epsilon(5.56, 0.25, 100)
    assert subsampled_epsilon(z, 0.25, 100) == pytest.approx(5.56, abs=0.01)
    assert noise_for_epsilon(15.57, 0.25, 100) < z
