"""Check conditional nested-output bounds without access to private predictions."""

from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from scripts.bound_nested_support import extra_fp_limits, nested_bounds
from src.stats.transportability import FrocCache

BASELINE = {"floor": 0.4, "cap": 3}
EXPANDED = {"floor": 0.1, "cap": 4}


def _negative(*scores):
    return SimpleNamespace(scores=np.asarray(scores, dtype=float))


@pytest.mark.parametrize(
    ("arm", "expected"),
    [
        (BASELINE, [0, 0, 0, 0]),
        ({"floor": 0.1, "cap": 3}, [0, 0, 0, 3]),
        ({"floor": 0.4, "cap": 4}, [0, 1, 1, 1]),
        (EXPANDED, [0, 1, 1, 5]),
    ],
)
def test_extra_slots_include_ties_at_cap_and_strict_floor(arm, expected):
    negatives = [_negative(0.9, 0.85, 0.8), _negative()]
    cutoffs = np.array([0.81, 0.8, 0.41, 0.4])
    np.testing.assert_array_equal(extra_fp_limits(cutoffs, negatives, BASELINE, arm), expected)


def test_nested_bounds_count_observed_and_omitted_ties_together():
    cache = FrocCache(
        ("positive", "negative"),
        np.array([3, 0]),
        np.array([0.9, 0.8, 0.8, 0.4]),
        np.array([0, 0, 1, 0]),
        np.array([True, True, False, True]),
        np.array([0, 2, 3]),
    )
    negatives = [_negative(0.9, 0.85, 0.8), _negative()]
    # At the three cutoffs the mandatory FP counts are 1, 4 and 4.
    # Filling every possible new slot raises those counts to 1, 5 and 9.
    budgets = [0, 0.25, 0.75, 1, 1.25, 2, 2.25]
    lower, upper = nested_bounds(cache, negatives, BASELINE, EXPANDED, budgets)
    np.testing.assert_array_equal(lower, [0, 1, 1, 1, 2, 2, 3])
    np.testing.assert_array_equal(upper, [0, 1, 1, 3, 3, 3, 3])
    exact = nested_bounds(cache, [], BASELINE, EXPANDED, [0, 0.5])
    np.testing.assert_array_equal(exact, [[1, 3], [1, 3]])


def test_no_predictions_and_invalid_support():
    empty = np.array([], dtype=int)
    cache = FrocCache(
        ("positive",), np.array([1]), empty.astype(float), empty, empty.astype(bool), empty
    )
    bounds = nested_bounds(cache, [_negative()], BASELINE, EXPANDED, [0, 1])
    np.testing.assert_array_equal(bounds, np.zeros((2, 2)))
    with pytest.raises(ValueError, match="Narrower arm"):
        nested_bounds(cache, [_negative()], EXPANDED, BASELINE, [0])
    cache.target_counts[0] = 0
    with pytest.raises(ValueError, match="No references"):
        nested_bounds(cache, [_negative()], BASELINE, EXPANDED, [0])


def test_public_nested_grid_matches_full_baselines_and_unconditional_bounds():
    root = Path("results")
    keys = ["detector", "seed", "arm", "budget"]
    nested = pd.read_csv(root / "nested_support_v1/per_run.csv").set_index(keys).sort_index()
    loose = (
        pd.read_csv(root / "froc_support_sensitivity_v1/per_run.csv").set_index(keys).sort_index()
    )
    assert nested.index.is_unique and nested.index.equals(loose.index)
    assert nested.references.equals(loose.references)
    assert (nested.min_tp >= 0).all() and (nested.min_tp <= nested.max_tp).all()
    assert (nested.max_tp / nested.references <= loose.full_cohort_upper + 1e-12).all()
    frozen = pd.read_csv(root / "threshold_repairability_v2/per_run.csv")
    external = frozen[frozen.dataset == "external"].set_index(["detector", "seed", "budget"])
    for arm in ("baseline", "higher_cap"):
        observed = nested.xs(arm, level="arm")
        assert observed.index.equals(external.sort_index().index)
        assert (observed.min_tp == observed.max_tp).all()
        np.testing.assert_allclose(
            observed.min_tp / observed.references, external.sort_index().threshold_ceiling
        )

    grouped = nested.assign(
        mean_lower=nested.min_tp / nested.references,
        mean_upper=nested.max_tp / nested.references,
        resolved_runs=nested.min_tp == nested.max_tp,
    )
    group_keys = ["detector", "arm", "budget"]
    calculated = grouped.groupby(level=group_keys).agg(
        {"mean_lower": "mean", "mean_upper": "mean", "resolved_runs": "sum"}
    )
    summary = pd.read_csv(root / "nested_support_v1/summary.csv").set_index(group_keys)
    pd.testing.assert_frame_equal(calculated, summary.sort_index())
