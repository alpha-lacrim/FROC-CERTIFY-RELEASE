# Reproduction map

## 1. Synthetic checks

Run the README commands. The tests in `test_threshold_repairability*.py` use the production exact-score cache and bipartite matching. The two annotation test modules exercise tied scores, brute-force rematching, assignment changes, insertion and deletion bounds, same-image interactions and nonidentifiability. The normal suite runs without a Git checkout. The VinDr test initializes its own temporary Git repository, uses an invented protocol and verifies the real ignore gate. Git itself is required.

## 2. Aggregate verification

Run `python -m scripts.verify_release` and `python -m scripts.audit_aggregates` in the locked environment. The first checks payload hashes, release links and the values in [the claim ledger](../evidence/claims.json) against the release tables. The paper text and full scientific manifests are separate. The second reconstructs means, omission contrasts and the matched-bound comparison. Add `--figures ../rebuilt` to redraw the aggregate displays and generate the comparison CSV. The original prediction matching, intervals and provenance cannot be inferred from these summaries. Projected JSON files expose only selected aggregate fields. Paths used by research runners for source objects are not download locations.

## 3. Authorized replay

Obtain the RSNA Stage 2 training archive, labels, class information and official mapping under the applicable provider terms. Check the files and mapping checksum against `configs/dataset.yaml`. Configure an access-controlled working copy with private raw and processed paths. Use `python -m src.data.prepare --config configs/dataset.yaml --metadata-only` followed by `--convert-images` in place of `--metadata-only`. Preserve split hashes and verify zero patient overlap. For VinDr-CXR, each qualified user must obtain approval and the official test archive independently. Set `VINDR_CXR_ROOT` locally. Do not send images or identifiers to third parties.

**The original archival overlay is required for strict replay.** Use a separate authorized research checkout with its original manifests, split files, protocol receipts, frozen editorial records and matching prediction bundles. Restore full upstream summaries in that checkout. Do not substitute released projections or manufacture new freeze checksums. The following commands apply there only.

```sh
python -m scripts.verify_frozen_external --mode freeze
python -m src.data.prepare_vindr --config configs/vindr_external_v1.yaml --adapter-config configs/vindr_adapter_v1.yaml --mode preflight
python -m scripts.verify_scientific_artifacts --manifest results/publication_artifact_manifest.json
python -m src.stats.run_threshold_repairability --config configs/threshold_repairability_v2.yaml --replay
python -m src.stats.run_froc_annotation --config configs/froc_annotation_v1.yaml --replay
python -m pytest -q --run-scientific
```

`authorized/` preserves original test modules that also inspect historical files. Run those checks in the original environment. Missing restricted inputs must remain errors. Projected tables support the two lower levels only.

## 4. Retraining

Use the CUDA 12.4 extra instead of cpu in a dedicated environment. The study used an RTX 4060 Laptop GPU with 8 GB, mixed precision and 16 GB system RAM. Acquire allowed pretrained weights and check hashes. Inspect the base configs (seed 17) and the seed42, seed137, seed271 and seed314 variants for each pipeline. Keep their distinct optimizer, accumulation, normalization, early stopping and precision settings.

```sh
python -m src.models.train_faster_rcnn --config configs/faster_rcnn.yaml --mode preflight
python -m src.models.train_faster_rcnn --config configs/faster_rcnn.yaml --mode benchmark
python -m src.models.train_faster_rcnn --config configs/faster_rcnn.yaml --mode train --approved-benchmark APPROVED_ESTIMATE.json
python -m src.models.train_yolo --config configs/yolo.yaml --mode prepare
python -m src.models.train_yolo --config configs/yolo.yaml --mode preflight
python -m src.models.train_yolo --config configs/yolo.yaml --mode train
```

Replace the estimate with a reviewed local benchmark. Repeat per configuration, retaining validation-selected checkpoints and run logs under the configured output directories. Recreate evaluation bundles using the matching evaluation settings. Keep predictions and trained weights outside version control. The original ten checkpoint hashes identify the archived models. Hardware, kernels and nondeterministic operations can change results on retraining.

## What can be reproduced?

| Task | Public scope | Additional requirements |
|---|---|---|
| Synthetic verification | Matching and edit tests | Locked CPU environment |
| Aggregate verification | Integrity and selected estimates | See CPU checks in the README |
| Figure reconstruction | Seven aggregate displays | Run `scripts.audit_aggregates --figures ../rebuilt` in the locked environment |
| Implementation inspection | Methods, protocols and configurations | None for reading |
| Dataset preparation | Code and protocols | Authorized data and original mapping records |
| Training | Recipes and scripts | Prepared datasets, initial weights and suitable hardware |
| Original inference | Checkpoint checksums | Original unpublished weights and authorized images |
| Case-level statistics | Estimators and sampling logic | Original predictions, reference boxes, clustering and draws |
| Full experimental reproduction | Partial supporting evidence | All restricted inputs and original software and hardware context. Exact numerical replay is not guaranteed |
