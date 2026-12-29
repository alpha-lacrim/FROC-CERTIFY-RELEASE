# Archive-only functions retained in authorized/. See docs/REPRODUCTION_MAP.md.
import pytest

from src.plot_froc_curves import (
    aggregate_froc_curve,
    load_froc_config,
    load_froc_rows,
    select_froc_operating_points,
)








def test_froc_budget_selection_is_non_interpolated_and_seed_specific() -> None:
    rows = [
        {
            "detector": "detector",
            "seed": seed,
            "threshold": threshold,
            "sensitivity": sensitivity,
            "fp_per_image": fp_per_image,
        }
        for seed in (17, 42, 137)
        for threshold, sensitivity, fp_per_image in (
            (0.3, 0.2, 0.1),
            (0.2, 0.5, 0.25),
            (0.1, 0.8, 0.6),
        )
    ]

    aggregate, per_seed = select_froc_operating_points(rows, (0.2, 0.5), tolerance=1e-12)

    low = next(row for row in aggregate if row["fp_per_image_budget"] == 0.2)
    high = next(row for row in aggregate if row["fp_per_image_budget"] == 0.5)
    assert low["sensitivity"] == pytest.approx(0.2)
    assert low["achieved_fp_per_image"] == pytest.approx(0.1)
    assert high["sensitivity"] == pytest.approx(0.5)
    assert high["achieved_fp_per_image"] == pytest.approx(0.25)
    assert len(per_seed) == 6
