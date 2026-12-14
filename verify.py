"""Check the inventory and demonstrate a single synthetic FROC point."""

import hashlib
import json
from pathlib import Path


def rates(hits, references, false_positives, images):
    if any(type(n) is not int or n < 0 for n in (hits, references, false_positives, images)):
        raise ValueError("Counts must be nonnegative integers")
    if hits > references or not images or not references:
        raise ValueError("Inconsistent counts or undefined rate")
    return hits / references, false_positives / images


if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    inventory = json.loads((root / "MANIFEST.json").read_bytes())
    for name, digest in inventory["files"].items():
        path = root / name
        if not path.resolve().is_relative_to(root) or path.is_symlink():
            raise SystemExit("Unsafe inventory entry")
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise SystemExit("File integrity check failed")
    recall, fppi = rates(3, 4, 2, 8)
    print(f"Listed files verified. Synthetic recall {recall}, false positives per image {fppi}")
