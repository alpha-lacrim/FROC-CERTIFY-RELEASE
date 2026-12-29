"""Cross-check deletion bounds and equality cases on the released counts."""
from fractions import Fraction
from statistics import median

import pandas as pd
import pytest

from scripts.audit_aggregates import compare


def test_published_tightness_grid():
    observed = compare()
    pd.testing.assert_frame_equal(
        observed,
        pd.read_csv("figures/tightness.csv"),
        check_exact=False,
        rtol=0,
        atol=1e-12,
    )
    keys = ["dataset", "entity", "budget", "deletions"]
    assert not observed.duplicated(keys).any()
    assert len(observed) == 2 * 3 * 5 * 2
    assert (observed.width_bound > 0).all()
    assert (observed.width_exact >= 0).all()
    for cohort, count, typical, minimum, maximum in (
        ("internal", 8, Fraction(41, 420), 0, Fraction(1, 6)),
        ("external", 10, Fraction(19, 45), Fraction(3, 10), Fraction(1, 2)),
    ):
        contrast = observed.loc[
            (observed.dataset == cohort) & (observed.entity == "faster_rcnn-yolo11s")
        ]
        assert len(contrast) == 10
        reductions = []
        for row in contrast.itertuples():
            # Five equally weighted runs on N-q surviving references.
            scale = 5 * (row.original_references - row.deletions)
            analytical = round(row.width_bound * scale)
            exact = round(row.width_exact * scale)
            assert analytical / scale == pytest.approx(row.width_bound, abs=1e-12)
            assert exact / scale == pytest.approx(row.width_exact, abs=1e-12)
            reduction = 1 - Fraction(exact, analytical)
            assert row.fraction_removed == pytest.approx(float(reduction), abs=1e-12)
            reductions.append(reduction)
        assert sum(value > 0 for value in reductions) == count
        assert median(reductions) == typical
        assert min(reductions) == minimum
        assert max(reductions) == maximum


def test_zero_analytical_width_is_undefined(monkeypatch):
    from scripts import audit_aggregates as audit

    original = audit.table

    def equal_endpoints(name):
        frame = original(name)
        frame["lower"] = 0.0
        frame["upper"] = 0.0
        return frame

    monkeypatch.setattr(audit, "table", equal_endpoints)
    assert audit.compare().fraction_removed.isna().all()
