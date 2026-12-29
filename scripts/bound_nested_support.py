"""Bound wider-support FROC conditional on nested output on unobserved negatives."""

import argparse
from pathlib import Path

import numpy as np

from scripts.evaluate_froc_support import checked
from src.analyze_external_failure import retained, same_predictions, select_indices
from src.evaluate_vindr_external import deserialize, read_gzip
from src.stats.run_statistics import load_coco_targets
from src.stats.run_vindr_statistics import read_json, read_yaml, require, write_csv
from src.stats.transportability import aligned_records, build_froc_cache


def extra_fp_limits(cutoffs, negatives, baseline, arm):
    """Count all extra slots that could reach each cutoff, including ties."""
    limits = np.zeros(len(cutoffs), dtype=np.int64)
    for pred in negatives:
        count = len(pred.scores)
        require(count <= baseline["cap"], "Baseline cap exceeded")
        if count == baseline["cap"]:
            # An extra candidate can tie the last retained score.
            highest = pred.scores.min()
        elif arm["floor"] < baseline["floor"]:
            # Native collection is strict, so equality with the old floor is possible.
            highest = baseline["floor"]
        else:
            continue
        limits += (cutoffs <= highest) * (arm["cap"] - count)
    return limits


def nested_bounds(cache, negatives, baseline, arm, budgets):
    """Compute the possible TP range under exact baseline-prefix preservation."""
    require(arm["floor"] <= baseline["floor"] and arm["cap"] >= baseline["cap"], "Narrower arm")
    require(cache.target_counts.sum() > 0, "No references")
    # Only the last member of a global tie can be a cutoff. FP-only levels
    # cannot improve recall; keeping them is harmless.
    cutoffs = cache.scores[cache.score_ends]
    tp = np.r_[0, np.cumsum(cache.matched)[cache.score_ends]]
    observed_fp = np.cumsum(~cache.matched)[cache.score_ends]
    stored = (
        np.sort(np.concatenate([pred.scores for pred in negatives])) if negatives else np.empty(0)
    )
    required_fp = observed_fp + len(stored) - np.searchsorted(stored, cutoffs, side="left")
    possible_fp = required_fp + extra_fp_limits(cutoffs, negatives, baseline, arm)
    limit = np.floor(np.asarray(budgets) * (len(cache.image_ids) + len(negatives)))
    lower = tp[np.searchsorted(np.r_[0, possible_fp], limit, side="right") - 1]
    upper = tp[np.searchsorted(np.r_[0, required_fp], limit, side="right") - 1]
    return lower, upper


def run(config_path, data_root):
    analysis = read_yaml(config_path)
    config = read_yaml(analysis["support_config"])
    sources = {i["path"]: i for i in read_json(config["diagnostic_summary"])["inputs"]}

    def source(path):
        return checked(sources[path], data_root)

    diagnostic = read_yaml(source(config["diagnostic_config"]))
    protocol = read_yaml(source(diagnostic["external_config"]))
    evaluation = protocol["evaluation"]
    budgets = evaluation["froc"]["fp_per_image_budgets"]
    targets, _ = load_coco_targets(source(protocol["outputs"]["local_annotations"]))
    selected = [targets[i] for i in select_indices(targets, diagnostic["selection"])]
    selected_ids = {t.image_id for t in selected}
    missing = [t for t in targets if t.image_id not in selected_ids]
    require(missing and all(not len(t.labels) for t in missing), "Omitted set must be negative")
    settings = diagnostic["arms"]
    baseline = settings["baseline"]
    collection = read_json(source(config["collection"]))
    require(collection["status"] == "complete", "Incomplete paired collection")
    for r in collection["runs"]:
        require(
            r["baseline_exact_replay"] and r["nested_retention_exact_replay"],
            "Missing original nesting check",
        )
        require(r["artifact"] == sources[r["artifact"]["path"]], "Collection receipt differs")
    archives = {(r["detector"], r["seed"]): r["artifact"]["path"] for r in collection["runs"]}
    results = []
    external = read_json(source(config["external_runs"]))
    expected = {
        (d, s) for d in protocol["models"]["detectors"] for s in protocol["models"]["seeds"]
    }
    require(len(archives) == len(collection["runs"]) and set(archives) == expected, "Bad grid")
    for run_info in external["runs"]:
        meta = run_info["metadata"]
        detector, seed = meta["detector"], meta["seed"]
        arms = read_gzip(source(archives.pop((detector, seed))))["arms"]
        original = deserialize(read_gzip(source(run_info["artifacts"][0]["path"]))["predictions"])
        original, _ = aligned_records(original, targets)
        by_id = {p.image_id: p for p in original}
        negatives = [by_id[t.image_id] for t in missing]
        widest = deserialize(arms["expanded"])
        for name in config["arms"]:
            arm = settings[name]
            predictions = deserialize(arms[name])
            for pred, target, wide in zip(predictions, selected, widest, strict=True):
                require(pred.image_id == target.image_id, "Arm membership or order differs")
                require(
                    same_predictions(pred, retained(wide, arm["floor"], arm["cap"])),
                    "Widest-arm reduction differs",
                )
                reduced = retained(pred, baseline["floor"], baseline["cap"])
                require(same_predictions(reduced, by_id[target.image_id]), "Nested replay failed")
            cache = build_froc_cache(
                predictions,
                selected,
                class_ids=tuple(protocol["ontology"]["canonical_classes"]),
                floor=arm["floor"],
                cap=arm["cap"],
                iou=evaluation["matching_iou_threshold"],
            )
            lower, upper = nested_bounds(cache, negatives, baseline, arm, budgets)
            for budget, low, high in zip(budgets, lower, upper, strict=True):
                results.append(
                    dict(
                        detector=detector,
                        seed=seed,
                        arm=name,
                        budget=budget,
                        references=int(cache.target_counts.sum()),
                        min_tp=int(low),
                        max_tp=int(high),
                    )
                )
    require(not archives, "Missing checkpoint")
    out = Path(analysis["output"])
    out.mkdir(parents=True, exist_ok=True)
    write_csv(out / "per_run.csv", results)
    summaries = []
    for detector in protocol["models"]["detectors"]:
        for arm in config["arms"]:
            for b in budgets:
                group = [
                    r
                    for r in results
                    if (r["detector"], r["arm"], r["budget"]) == (detector, arm, b)
                ]
                summaries.append(
                    dict(
                        detector=detector,
                        arm=arm,
                        budget=b,
                        mean_lower=np.mean([r["min_tp"] / r["references"] for r in group]),
                        mean_upper=np.mean([r["max_tp"] / r["references"] for r in group]),
                        resolved_runs=sum(r["min_tp"] == r["max_tp"] for r in group),
                    )
                )
    write_csv(out / "summary.csv", summaries)
    for r in summaries:
        if r["arm"] == "expanded":
            print(r)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--data-root", type=Path, default=Path("data"))
    args = parser.parse_args()
    run(args.config, args.data_root)
