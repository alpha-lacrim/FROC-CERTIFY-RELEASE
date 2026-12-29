"""Leave out one checkpoint per pipeline, keeping its identity across cohorts."""

import argparse
from itertools import product
from pathlib import Path
from statistics import fmean

from src.stats.run_threshold_repairability import read_csv
from src.stats.run_vindr_statistics import (
    read_json,
    read_yaml,
    require,
    verify_artifact,
    write_csv,
)


def index_values(rows, column, expected):
    """Reject duplicate or missing runs before computing equally weighted means."""
    data = {}
    for row in rows:
        key = (row["detector"], int(row["seed"]), float(row["budget"]))
        value = float(row[column])
        require(key not in data and 0 <= value <= 1, f"Duplicate or invalid {column}: {key}")
        data[key] = value
    require(data.keys() == expected, f"Incomplete or unexpected {column} grid")
    return data


def summarize(protocol, cutoff_rows, expanded_rows):
    detectors = protocol["models"]["detectors"]
    seeds = protocol["models"]["seeds"]
    budgets = protocol["evaluation"]["froc"]["fp_per_image_budgets"]
    require(len(set(seeds)) == len(seeds) >= 2, "Need distinct checkpoints")
    expected = set(product(detectors, seeds, budgets))
    internal, external = [
        index_values(
            (row for row in cutoff_rows if row["dataset"] == cohort),
            "threshold_ceiling",
            expected,
        )
        for cohort in ("internal", "external")
    ]
    expanded = index_values(expanded_rows, "full_cohort_upper", expected)
    faster, yolo = "faster_rcnn", "yolo11s"
    require(set(detectors) == {faster, yolo}, "Unexpected detector contrast")
    omissions, summary = [], []
    for budget in budgets:
        row = {"budget": budget, "runs_retained": len(seeds) - 1}
        external_means = {}
        for detector, label in ((faster, "faster"), (yolo, "yolo")):
            estimates = []
            for omitted in seeds:
                # The same trained model is omitted from all three measurements.
                keys = [(detector, seed, budget) for seed in seeds if seed != omitted]
                rsna, vindr, upper = (
                    fmean(values[key] for key in keys) for values in (internal, external, expanded)
                )
                estimates.append(
                    dict(
                        detector=detector,
                        budget=budget,
                        omitted_seed=omitted,
                        internal=rsna,
                        external=vindr,
                        gap=rsna - vindr,
                        expanded_upper=upper,
                        expanded_gap=rsna - upper,
                    )
                )
            omissions.extend(estimates)
            external_means[detector] = [result["external"] for result in estimates]
            for metric in ("gap", "expanded_gap"):
                values = [result[metric] for result in estimates]
                row[f"{label}_{metric}_min"] = min(values)
                row[f"{label}_{metric}_max"] = max(values)
        # Matching seed numbers across frameworks would restrict the omission set.
        differences = [a - b for a, b in product(external_means[faster], external_means[yolo])]
        row["external_difference_min"] = min(differences)
        row["external_difference_max"] = max(differences)
        summary.append(row)
    return omissions, summary


def run(config_path):
    config = read_yaml(config_path)
    sources = {r["path"]: r for r in read_json(config["inventory"])["artifacts"]}
    for field in ("cutoff_runs", "support_runs"):
        verify_artifact(sources[config[field]])
    expanded = [r for r in read_csv(config["support_runs"]) if r["arm"] == config["support_arm"]]
    omissions, summary = summarize(
        read_yaml(config["protocol"]), read_csv(config["cutoff_runs"]), expanded
    )
    output = Path(config["public_output"])
    output.mkdir(exist_ok=True, parents=True)
    write_csv(output / "omissions.csv", omissions)
    write_csv(output / "summary.csv", summary)
    print(f"Verified {len(omissions)} checkpoint omissions across {len(summary)} budgets.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    run(parser.parse_args().config)
