from __future__ import annotations

import numpy as np
import pytest

from src.bisimulation import (
    block_bootstrap_mean_ci,
    js_divergence,
    kernel_distance,
    persistence_kernel,
    sequence_logloss,
    smoothed_kernel,
    transition_counts,
)

RNG = np.random.default_rng(24024)
COUNT_MATRICES = [RNG.integers(0, 50, size=(4, 4)) for _ in range(24)]
DISTRIBUTION_PAIRS = [(RNG.random(4), RNG.random(4)) for _ in range(32)]


@pytest.mark.parametrize("counts", COUNT_MATRICES)
def test_smoothed_kernel_rows_sum_to_one(counts):
    kernel = smoothed_kernel(counts, 0.5)
    assert np.all(kernel > 0)
    assert np.allclose(kernel.sum(axis=1), 1.0)


@pytest.mark.parametrize("counts", COUNT_MATRICES)
def test_persistence_kernel_rows_sum_to_one_and_share_diagonal(counts):
    kernel = persistence_kernel(counts, 0.5)
    assert np.all(kernel > 0)
    assert np.allclose(kernel.sum(axis=1), 1.0)
    assert np.allclose(np.diag(kernel), np.diag(kernel)[0])


@pytest.mark.parametrize("left,right", DISTRIBUTION_PAIRS)
def test_js_divergence_is_symmetric_and_bounded(left, right):
    forward = js_divergence(left, right)
    reverse = js_divergence(right, left)
    assert forward == pytest.approx(reverse, abs=1e-14)
    assert 0.0 <= forward <= 1.0 + 1e-12


@pytest.mark.parametrize("value", [RNG.random(4) for _ in range(32)])
def test_js_divergence_identity_is_zero(value):
    assert js_divergence(value, value) == pytest.approx(0.0, abs=1e-14)


def test_transition_counts_known_sequence():
    sequences = [{"states": [0, 1, 1, 3]}, {"states": [3, 0]}]
    counts = transition_counts(sequences)
    expected = np.zeros((4, 4), dtype=int)
    expected[0, 1] = 1
    expected[1, 1] = 1
    expected[1, 3] = 1
    expected[3, 0] = 1
    assert np.array_equal(counts, expected)


def test_kernel_distance_identical_is_zero():
    kernel = smoothed_kernel(np.eye(4, dtype=int) * 10)
    distance = kernel_distance(kernel, kernel)
    assert distance["mean_row_js"] == pytest.approx(0.0, abs=1e-14)
    assert distance["max_row_js"] == pytest.approx(0.0, abs=1e-14)


def test_sequence_logloss_prefers_correct_deterministic_kernel():
    kernel = np.full((4, 4), 1e-6)
    np.fill_diagonal(kernel, 1.0 - 3e-6)
    kernel = kernel / kernel.sum(axis=1, keepdims=True)
    loss = sequence_logloss(kernel, [{"states": [0, 0, 0, 0]}])
    assert loss["mean_bits"] < 1e-4
    assert loss["transition_count"] == 3


def test_bootstrap_is_deterministic_for_fixed_seed():
    values = [[0.1, 0.2, 0.3, 0.4], [-0.1, 0.0, 0.1]]
    first = block_bootstrap_mean_ci(values, seed=77, replicates=128, block_length=2)
    second = block_bootstrap_mean_ci(values, seed=77, replicates=128, block_length=2)
    assert first == second
    assert first["lower"] <= first["mean"] <= first["upper"]
