# FROC-Certify

[![CPU checks](https://github.com/alpha-lacrim/FROC-CERTIFY-RELEASE/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/alpha-lacrim/FROC-CERTIFY-RELEASE/actions/workflows/ci.yml) ![Python 3.11](https://img.shields.io/badge/Python-3.11-blue) [![License](https://img.shields.io/badge/license-AGPL--3.0--only-blue)](LICENSE)

**Threshold Repairability and Shared-Annotation FROC Certificates for Cross-Dataset Lung-Opacity Detection**

Research software accompanying an unpublished manuscript. The study has not undergone journal peer review or clinical validation.

When external sensitivity collapses, which missed findings could a lower cutoff recover? And if a reference finding is omitted, how does evaluating both pipelines against the same change alter their comparison?

We use a fixed set of retained detections. Budgeted recall, the gain from relaxing the budget, the loss from greedy assignment, and the fraction without one-to-one geometric coverage sum to one. The second analysis bounds changes to the complete-score FROC endpoint and enumerates shared deletions. Two detectors can have identical curves and still depend on different reference objects.

![Shared and independent deletion ranges in percentage points](figures/deletion.png)

## What a change in cutoff could recover

We specified five budgets before external inference and chose 0.25 false positives per image for illustration after seeing the results. At every budget, both pipelines had lower mean cutoff ceilings externally. Each ceiling averages the best feasible cutoff recall from each of five runs.

| Pipeline | RSNA ceiling | VinDr-CXR ceiling |
|---|---:|---:|
| Faster R-CNN | 36.6% | 8.6% |
| YOLO11s | 26.6% | 3.4% |

The ceilings use reference labels retrospectively. They do not measure performance at a deployable cutoff. With the same two external references omitted, the difference ranged from 3.66 to 5.81 percentage points. The ranges above use common subsets (All), separate subsets per pipeline (Detector), or separate subsets per model run (Run). The dashed line marks the unedited contrast. Four of five marginal external contrast intervals included zero. The annotation ranges describe hypothetical changes, with no error probability attached.

Across ten external settings, enumerating common omissions reduced the width of the analytical difference bounds by 30–50% (median 42.2%). In the internal cohort, eight of ten ranges narrowed (median reduction across all ten, 9.8%). These are retrospective comparisons on fixed outputs. See [the full grid](figures/tightness.csv) and [the deletion-only comparison](docs/SUPPLEMENTARY.md#additional-retrospective-check-of-tightness).

## Start with the CPU checks

Use Python 3.11, uv and Git on Windows or Linux. Run from the project root. Installation needs access to dependency indexes or a populated cache. The test fixture initializes a temporary Git repository even from a ZIP.

```sh
uv lock --check
uv sync --locked --extra cpu --group dev
uv run --locked --extra cpu python -m scripts.verify_release
uv run --locked --extra cpu python -m pytest -q tests/test_threshold_repairability.py tests/test_threshold_repairability_v2.py tests/test_froc_annotation.py tests/test_shared_annotation_worked_examples.py
uv run --locked --extra cpu python -m scripts.audit_aggregates
uv run --locked --extra cpu python -m pytest -q
```

The public release checks 619 aggregate bindings. The separate manuscript audit checks 642 claims across the article and supplement, including 23 additional bindings.

The tests use the actual matching, assignment, transport and deletion code on synthetic inputs. Read the [worked examples](docs/MATHEMATICAL_VERIFICATION.md) and [proofs](docs/FROC_ANNOTATION_METHOD_V1.md). Rebuild displays with `uv run --locked --extra cpu python -m scripts.audit_aggregates --figures ../rebuilt`. Numerical agreement with a table does not verify how a model predicted an individual case.

## Navigate the evidence

- `src/data` prepares authorized inputs and `src/models` contains training pipelines. `configs` holds protocols and per-seed settings. `src/stats` implements the analyses. `scripts` contains runners and verification tools.
- [Evidence and reproduction levels](docs/REPRODUCTION_MAP.md) explain aggregate checks, restricted replay and retraining. [Supplement](docs/SUPPLEMENTARY.md) indexes S1–S14. [Checkpoint digests](results/checkpoint_release_manifest.json) identify unavailable weights. The manifest inventories released bytes.
- No radiographs, image-level predictions, split identities, bootstrap draws or model weights are distributed. Use [RSNA](https://www.rsna.org/artificial-intelligence/ai-image-challenge/rsna-pneumonia-detection-challenge-2018) and [VinDr-CXR](https://physionet.org/content/vindr-cxr/1.0.0/) only under the applicable agreements. Do not commit generated data.

The external study used 84 positive images and 95 target boxes. Patient linkage was unavailable externally. Labels, acquisition and training recipes differ. This retrospective analysis neither isolates the cause of the loss nor demonstrates a clinical benefit. Candidate floors and caps bound every conclusion. Do not use this software for patient care.

## Citation and access

Cite FROC-Certify as software with the full Git revision used. The [scientific evidence snapshot](https://github.com/alpha-lacrim/FROC-CERTIFY-RELEASE/tree/ca0705c12eb7efdc7eec038519370951c56f7b38) preserves the original aggregate tables. See [CITATION.cff](CITATION.cff) for software citation and [notices](NOTICES.md) for attribution. Project software retains [AGPL-3.0-only](LICENSE). No dataset rights or permission to redistribute third-party weights accompany it.