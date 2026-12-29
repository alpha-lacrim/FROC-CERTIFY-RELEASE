"""A shared omission across cohorts need not be shared between pipelines."""

import pytest

from scripts.evaluate_run_sensitivity import summarize


def test_omissions_keep_checkpoint_identity_and_cross_detectors_independently():
    protocol = {
        "models": {"detectors": ["faster_rcnn", "yolo11s"], "seeds": [17, 42, 137]},
        "evaluation": {"froc": {"fp_per_image_budgets": [0.25]}},
    }
    original, expanded = [], []
    for detector in protocol["models"]["detectors"]:
        for seed, value in zip(protocol["models"]["seeds"], [0.1, 0.3, 0.5], strict=True):
            key = dict(detector=detector, seed=seed, budget=0.25)
            original.append(dict(key, dataset="internal", threshold_ceiling=value + 0.4))
            original.append(dict(key, dataset="external", threshold_ceiling=value))
            expanded.append(dict(key, full_cohort_upper=value + 0.1))
    omissions, (bounds,) = summarize(protocol, original, expanded[::-1])
    assert len(omissions) == 6
    for result in omissions:
        assert result["gap"] == pytest.approx(0.4)
        assert result["expanded_gap"] == pytest.approx(0.3)
    # Pairing identical seed labels would incorrectly produce [0, 0].
    assert bounds["external_difference_min"] == pytest.approx(-0.2)
    assert bounds["external_difference_max"] == pytest.approx(0.2)
    with pytest.raises(ValueError, match="Duplicate"):
        summarize(protocol, original, [*expanded, expanded[0]])
    with pytest.raises(ValueError, match="Incomplete"):
        summarize(protocol, original[:-1], expanded)
