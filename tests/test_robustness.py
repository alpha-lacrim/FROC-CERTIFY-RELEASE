# Archive-only functions retained in authorized/. See docs/REPRODUCTION_MAP.md.
from pathlib import Path

from src.robustness.run_robustness import (
    SamplingSettings,
    _largest_remainder_allocation,
    draw_stratified_subsample,
    load_robustness_config,
)

ROOT = Path(__file__).parents[1]
CONFIG_PATH = ROOT / "configs" / "corruptions.yaml"


def test_phase6_config_is_primary_seed_and_matches_required_grid() -> None:
    config = load_robustness_config(CONFIG_PATH)

    assert config.seed == 17
    assert config.sampling.size == 300
    assert {item.detector for item in config.detectors} == {"faster_rcnn", "yolo11s"}
    assert len(config.corruptions) == 7
    assert all(len(item.levels) == 5 for item in config.corruptions)
    assert config.evaluation.score_threshold == 0.25
    assert config.evaluation.coco_minimum_score == 0.001


def test_largest_remainder_allocation_is_exact_and_proportional() -> None:
    allocation = _largest_remainder_allocation(
        {
            "Lung Opacity": 169,
            "No Lung Opacity / Not Normal": 331,
            "Normal": 250,
        },
        300,
    )

    assert allocation == {
        "Lung Opacity": 68,
        "No Lung Opacity / Not Normal": 132,
        "Normal": 100,
    }
    assert sum(allocation.values()) == 300


