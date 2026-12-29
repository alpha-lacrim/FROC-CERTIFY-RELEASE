# Candidate floor and detection cap on VinDr-CXR

We re-evaluated the archived external diagnostic predictions from the same five
checkpoints per detector. The diagnostic sample contains all 84 target-positive
images (95 boxes) and 84 previously selected negatives. Holding the sample and
the image conversion fixed, the baseline and widest settings used separate
inference passes. Filtering the widest output at its original precision, with
stable truncation, yields the two single-change arms. The replay verifies the
receipt and prediction hashes, agreement with the original full-cohort predictions
on all 168 selected images, and exact nesting of all four saved candidate sets.

The analysis applies the study's one-to-one matcher at IoU 0.50 and includes
all detections sharing a score at each cutoff. The following numbers give
equal-run mean recall on the diagnostic sample in percent. All 168 images
enter its FP/image denominator.

| Detector and support | 0.125 FP/image | 0.25 | 0.5 | 1 | 2 |
|---|---:|---:|---:|---:|---:|
| Faster R-CNN, all four arms | 3.37 | 5.89 | 8.84 | 10.32 | 14.32 |
| YOLO11s, floor 0.00001, cap 100 or 300 | 1.26 | 1.89 | 4.63 | 6.74 | 9.05 |
| YOLO11s, floor 0.000001, cap 100 or 300 | 1.26 | 1.89 | 4.63 | 6.74 | 9.26 |

### What the sample establishes for the complete external cohort

At any fixed cutoff each omitted image has zero reference boxes. Adding those
images can only add false positives, and the total possible number of matches
stays fixed. Give the 168 observed images the full allowance
`floor(3,000 × budget)` and ignore every false positive on the remaining
2,832 images. Any cutoff feasible on all 3,000 images is feasible under this
optimistic rule, with identical TP count and recall denominator. Scores seen
only on omitted images cannot add a TP. Maximizing over the observed
whole-score prefixes therefore upper-bounds full-cohort recall for each run
and, after averaging, the mean run-level ceiling. The comparison assumes the
same per-image detector predictions, preprocessing, NMS and strict reference
task. It requires no model of false-positive scores on the omitted negatives.

With floor 0.000001 and cap 300 the complete-cohort upper bounds at 0.25 FP/image
were 22.74% for Faster R-CNN and 12.84% for YOLO11s. Both fall below the original
RSNA estimates, 36.64% and 26.64% respectively. The same comparison holds
at each of the five budgets for these cohorts and checkpoints. The actual
widened full-cohort recall could be lower. The data do not establish its exact
value, the full-cohort ranking under widening, or performance at other support
settings. These are finite-cohort bounds; no population confidence interval
or clinical repair is inferred.

### A tighter calculation conditional on nested retained predictions

The preceding upper bound discards all predictions on omitted negatives.
We also asked what follows if applying the original strict floor and stable
top-100 cap to a wider collection reproduces the original predictions on
**each** omitted negative. We verified this nesting on the 168 observed images
in all ten runs. We cannot check it on the other 2,832 images with these
archives. A change to native filtering, tie order or NMS could violate it.
The first bound above remains useful even in that case.

At cutoff t, count the observed false positives on the 168 images and add
every original detection scoring at least t on omitted negatives. Call this
sum L(t). Under nesting these false positives are unavoidable. An omitted
image with m original detections has at most (new cap − m) extra detections.
If the original cap was reached, an extra detection can at most tie the last
retained score. Below the original cap it can at most equal the old floor
when the floor is lowered, and no extra detection is possible if the floor
is unchanged. Count all spare slots whose upper score reaches t, including
ties, and add them to L(t) to obtain U(t).

Thus L(t) ≤ actual FP(t) ≤ U(t) at every cutoff. The TP count is known
because the omitted images are negative. Maximizing TP subject to U(t) ≤ B
gives a lower bound, and maximizing it subject to L(t) ≤ B gives an upper
bound. Include reject-all and evaluate only whole score groups from the
observed sample. A cutoff seen only on a negative image cannot add a TP
and can only consume budget. Divide each endpoint by 95 and average over
the five runs. This argument does not require independence between images.

| Expanded floor and cap, conditional mean recall (%) | 0.125 | 0.25 | 0.5 | 1 | 2 |
|---|---:|---:|---:|---:|---:|
| Faster R-CNN | 5.68 | 8.63 | 9.47 | 11.79 | 16.42 |
| YOLO11s | 1.89 | 3.37 | 6.11 | 7.79–8.42 | 9.89–11.37 |

A single value means the two endpoints agree in every run **under nesting**.
The cap-only change gives the baseline in all runs. Lowering the floor alone
gives the same bounds as changing both settings. The 1 and 2 FP/image
endpoints remain unresolved for one YOLO11s run. These are deterministic
constraints on possible recall. They carry no sampling confidence level and
do not substitute for inference on the omitted negatives.
See the [200 per-run intervals](../results/nested_support_v1/per_run.csv)
and [40 summary rows](../results/nested_support_v1/summary.csv).

### Does any single run drive the shortfall?

For each detector we omitted the same checkpoint from the internal mean,
external mean and optimistic expanded upper bound. We repeated this for
each of the five choices. To compare external means we crossed the two
sets of omissions, since equal seed numbers do not pair the frameworks.
At 0.25 FP/image, every four-run internal mean exceeded its corresponding
optimistic expanded upper bound by at least 12.67 percentage points for
Faster R-CNN and 13.22 for YOLO11s. This calculation uses the first bound,
without assuming nesting on omitted images. The [omissions](../results/run_sensitivity_v1/omissions.csv)
and [extrema](../results/run_sensitivity_v1/summary.csv) reuse the fitted
models. They measure sensitivity to individual runs and cannot isolate a
training hyperparameter or replace the joint bootstrap.

### Reproduction

From the repository root in the scientific environment (set STUDY_DATA_ROOT to the local directory containing `processed/`):

```powershell
.\.venv\Scripts\python.exe -m scripts.evaluate_froc_support --config configs/froc_support_sensitivity_v1.yaml --data-root "$env:STUDY_DATA_ROOT"
.\.venv\Scripts\python.exe -m scripts.bound_nested_support --config configs/nested_support_v1.yaml --data-root "$env:STUDY_DATA_ROOT"
.\.venv\Scripts\python.exe -m scripts.evaluate_run_sensitivity --config configs/run_sensitivity_v1.yaml
.\.venv\Scripts\python.exe -m pytest -q tests/test_nested_support.py tests/test_run_sensitivity.py
.\.venv\Scripts\python.exe -m pytest -q tests/test_froc_support_sensitivity.py tests/test_external_failure.py
```

The [per-run endpoints](../results/froc_support_sensitivity_v1/per_run.csv)
contain matched counts, observed recall, floor-limit flags and complete-cohort
upper bounds. The [summary](../results/froc_support_sensitivity_v1/summary.csv)
averages each quantity over the same five runs. No new operating threshold is
exported. The original diagnostic protocol
documents how the comparable arms and their image set were produced.
