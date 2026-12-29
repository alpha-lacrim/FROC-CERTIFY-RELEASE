# Supplementary evidence

The following sections accompany the cross-dataset study. All estimates are conditional on the study design. The supplementary archive cannot regenerate predictions or case-level resampling from aggregates.

## S1. Cohort, split, and provenance records

The patient mapping placed all examinations for each NIH group in a single partition. [Cohort descriptors](../results/tables/rsna_cohort_characteristics.csv) summarize availability. Restricted group membership and DICOM metadata are excluded.

## S2. Full clean seed-level comparison

[Per-run metrics](../results/tables/detector_comparison_per_seed.csv) retain the low-score YOLO run. Zero predictions count toward the fixed-threshold results. Undefined matched-box statistics do not become zero.

## S3. Operating-point and threshold evidence

The historical three-run policy transferred cutoffs of 0.69 and 0.05. [Five-run post-hoc sensitivity](../results/tables/threshold_selection_test_operating_points_n5_validation_sensitivity.csv) changes the validation cohort of runs. No VinDr threshold was fitted.

## S4. Calibration and exploratory raw-score utility

[Detection calibration](../results/tables/calibration_summary_v2.csv) concerns emitted boxes. The result depends on binning and retained support. It provides no estimate of individual patient risk.

## S5. Complete digital corruption and acquisition shift grids

The original grid is specified by [corruption settings](../configs/corruptions.yaml) and [acquisition shifts](../configs/acquisition_shifts.yaml). [Acquisition results](../results/tables/acquisition_shift_results.csv) summarize controlled changes. Stored-pixel simulations cannot be interpreted as scanner interventions. Full case-level stress results require authorized replay.

## S6. Explainability and sanity evidence

[Sanity controls](../results/tables/gradcam_sanity_v2_summary.csv) test primary checkpoints under specified perturbations. Localization and changes in maps do not establish clinical reasoning. No radiographic panels are included.

## S7. Statistical evidence and archives

[Internal comparison](../results/tables/statistical_clean_comparison.csv) distinguishes conditional permutation tests with Holm adjustment from marginal bootstrap estimates. Independent run samples represent within-recipe variation. Repeated seed labels are not randomized blocks.

## S8. Decisions, limitations, and reproduction

See [verification levels](REPRODUCTION_MAP.md) and [timing](COMPUTE_TIMING.md). The principal timing unit is a single decoded host image. Independent training runs and timing repetitions answer different questions.

## S9. Frozen external testing and transportability

[Run-level measurements](../results/vindr_external_v1/statistics/per_run.csv) and [intervals](../results/vindr_external_v1/statistics/intervals.csv) describe each cohort separately. The five budgets predate external inference. Detailed reporting at 0.25 FP/image was chosen retrospectively. External resampling treats images as units because repeated patient linkage is unknown. Intervals can be too narrow if several images belong to one patient.

## S10. YOLO numerical inference-path sensitivity

[Precision control](../results/logs/phase53_yolo_numerical_path_v1/aggregate.csv) compares internal numerical paths. Small changes in means do not establish equivalence or identical detections.

## S11. Post-hoc external generalization analysis

[Changes](../results/external_generalization_v1/change_intervals.csv) couple checkpoint multiplicities across domains. [Standardization](../results/external_generalization_v1/prevalence_intervals.csv) holds the conditional internal case mix fixed. The resulting weighted metric differs from official COCO AP.

## S12. Controlled external failure diagnostic

[Paired comparisons](../results/external_failure_isolation_v1/paired_changes.csv) and [support bounds](FROC_SUPPORT_SENSITIVITY_V1.md) include all positive images and a fixed negative subset. Giving this subset the full FP budget is optimistic. Unseen negatives could consume more of it. The nested analysis requires an additional filtering assumption.

## S13. Fixed-output threshold repairability

[Components](../results/threshold_repairability_v2/per_run.csv) sum to one on the archived support. [Controlled changes](../results/threshold_repairability_v2/perturbations.csv) retain all 580 interventions across five budgets. They change scores or candidate membership in software. Their effects cannot identify clinical causes. [Run omissions](../results/run_sensitivity_v1/summary.csv) assess influence.

## S14. Shared-annotation FROC certificates

Read the [proofs](FROC_ANNOTATION_METHOD_V1.md) and [worked examples](MATHEMATICAL_VERIFICATION.md). [Exact deletion extrema](../results/froc_annotation_v1/exact_deletions.csv) hold the candidate set fixed. [Endpoint intervals](../results/froc_annotation_v1/intervals.csv) refer to conservative bounds. They are separate from the exact census.

### Additional retrospective check of tightness

For deletions alone, for each run the lower endpoint is the positive part of C(B−d)−d divided by N−d. While positive, the numerator decreases by at least one per deletion and never exceeds the remaining count. The lower bound therefore cannot increase. The upper endpoint min(1,C(B)/(N−d)) cannot decrease. Opposite-endpoint subtraction and fixed run means preserve nesting. Hence the deletion-only envelope through q edits equals the conservative bound at q for q below N. Exact attainable sets at q and through q need not be equal.

At 0.25 FP/image, all columns below are Faster R-CNN minus YOLO11s recall in percentage points, except the final column, which is the fraction of analytical width removed. The comparison uses the original support, common edits, the same runs, matching and budget. No mixed or independent-edit bound enters it.

| Cohort | Deleted | Analytical | Exact shared | Excess width | Removed |
|---|---:|---:|---:|---:|---:|
| RSNA | 1 | 9.51–10.56 | 9.51–10.41 | 0.15 | 14.3% |
| RSNA | 2 | 9.17–10.98 | 9.17–10.68 | 0.30 | 16.7% |
| VinDr | 1 | 4.26–6.38 | 4.47–5.53 | 1.06 | 50.0% |
| VinDr | 2 | 3.23–7.53 | 3.66–5.81 | 2.15 | 50.0% |

All 60 [comparisons](../figures/tightness.csv) for the two pipelines and their difference satisfied containment across both cohorts, both deletion counts and all five budgets. The analytical and independent-run ranges happen to agree in the last row. Their definitions differ. For that row, independent detector-specific deletion sets give 3.44–6.88 points. Sharing a single subset removes 37.5% of that width or 50% relative to independent runs, computed before rounding.
For each comparison we computed one minus the ratio of exact to analytical width before rounding. Relative reduction is undefined if the analytical width is zero. All 60 analytical widths were positive. For the between-detector contrast, the internal median was 9.8% with eight of ten ranges strictly narrower. In the external cohort all ten narrowed by 30–50%, with a median of 42.2%. The medians include every setting in each cohort, including both internal ties. The [regression tests](../tests/test_certificate_tightness.py) check these statements and the zero-width convention.
