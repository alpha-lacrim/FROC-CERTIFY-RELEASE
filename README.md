# FROC-Certify

Unpublished research software · Local review draft · No formal journal peer review

A free-response receiver operating characteristic (FROC) curve relates the fraction of reference objects found to the number of false positives per image. This small teaching example checks the arithmetic at a single operating point using invented counts. It contains no observations from a study.

## Try it with Python 3.11

From this directory, using only the standard library, run

```sh
python -I -B verify.py
python -B -m unittest discover -s tests -p test_counts.py
```

The first command checks the listed files against `MANIFEST.json` and prints an example. Finding three of four objects gives recall 0.75. Two false positives across eight images give 0.25 false positives per image. The second command checks the calculation, including a sample without reference objects. Compare the manifest against an independently trusted copy before relying on its digests.

## Scope and use

These checks establish file consistency and arithmetic only. They provide no evidence about detector performance. Rechecking study measurements would require authorized predictions, annotations and evaluation settings. Repeating training or inference would also require authorized images and the relevant training environment or checkpoints. This example supplies none of those inputs, model weights or clinical validation. Use it for research and education only. Do not use it to make decisions about patient care.

The example runs directly from source. There is no package installation or automated workflow. Software terms appear in [LICENSE](LICENSE) under AGPL-3.0-only. See [citation metadata](CITATION.cff) for the software title and [change history](CHANGELOG.md) for scope. Use the snapshot identifier in `MANIFEST.json` to distinguish drafts. No article citation or persistent identifier has been assigned here.
