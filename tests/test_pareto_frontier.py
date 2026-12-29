# Archive-only functions retained in authorized/. See docs/REPRODUCTION_MAP.md.
from dataclasses import replace

import pytest

from src.plot_pareto_frontier import (
    ParetoPoint,
    dominance_by_panel,
    load_pareto_config,
    load_pareto_points,
    strict_detector_dominance,
)


def _point(detector: str, seed: int, *, fps: float, map_value: float) -> ParetoPoint:
    return ParetoPoint(
        detector=detector,
        seed=seed,
        run_id=f"{detector}-{seed}",
        map_50_95=map_value,
        recall=map_value,
        recall_threshold=0.25,
        throughput_fps=fps,
        mean_latency_ms=1000 / fps,
        total_parameters=1,
        estimated_gflops=1,
    )






def test_strict_dominance_requires_both_seed_clouds_to_be_ordered() -> None:
    points = [
        _point("a", 1, fps=20, map_value=0.8),
        _point("a", 2, fps=22, map_value=0.9),
        _point("b", 1, fps=10, map_value=0.4),
        _point("b", 2, fps=12, map_value=0.5),
    ]

    assert (
        strict_detector_dominance(
            points,
            x_field="throughput_fps",
            y_field="map_50_95",
            x_direction="higher",
            y_direction="higher",
        )
        == "a"
    )

    trade_off = [
        replace(point, throughput_fps=5) if point.detector == "a" else point for point in points
    ]
    assert (
        strict_detector_dominance(
            trade_off,
            x_field="throughput_fps",
            y_field="map_50_95",
            x_direction="higher",
            y_direction="higher",
        )
        is None
    )




def test_config_rejects_missing_compute_table(tmp_path) -> None:
    config = load_pareto_config("configs/pareto.yaml")
    broken = config.model_copy(
        update={
            "inputs": config.inputs.model_copy(
                update={"compute_tables": (*config.inputs.compute_tables, tmp_path / "missing.csv")}
            )
        }
    )

    with pytest.raises(FileNotFoundError, match="required Pareto input is missing"):
        load_pareto_points(broken)
