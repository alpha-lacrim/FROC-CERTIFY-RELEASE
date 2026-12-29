"""Negative controls use an isolated copy of the exact distribution."""
from pathlib import Path
import json
import shutil
import pytest
from scripts.verify_release import verify

@pytest.mark.parametrize("mutation",["missing","changed","extra"])
def test_integrity_rejects_mutations(tmp_path,mutation):
    data=json.loads(Path("MANIFEST.json").read_bytes())
    for name in ["MANIFEST.json"]+[e["path"] for e in data["artifacts"]]:
        dst=tmp_path/name
        dst.parent.mkdir(exist_ok=True,parents=True)
        shutil.copyfile(name,dst)
    evidence=tmp_path/"results/froc_annotation_v1/exact_deletions.csv"
    if mutation=="missing":
        evidence.unlink()
    elif mutation=="changed":
        evidence.write_bytes(b"synthetic tampering")
    else:
        (tmp_path/"unlisted.csv").write_bytes(b"synthetic")
    with pytest.raises(ValueError):
        verify(tmp_path)
