"""Verify the curated scientific distribution without a research checkout."""
from pathlib import Path
import hashlib
import json
import re
import csv
import stat
from scripts.verify_paper_claims import evaluate_source

def require(test, reason):
    if not test:
        raise ValueError(reason)

def verify(root):
    root=root.resolve()
    data=json.loads((root/'MANIFEST.json').read_bytes())
    entries={e['path']:e for e in data['artifacts']}
    require(len(entries)==len(data['artifacts']),"Duplicate paths")
    require({'LICENSE','README.md','evidence/claims.json','scripts/audit_aggregates.py','src/stats/froc_annotation.py','src/stats/threshold_repairability.py'}<=set(entries),"Incomplete release")
    for path in root.rglob('*'):
        name=path.relative_to(root).as_posix()
        if path.relative_to(root).parts[0] in {'.git','.venv','.pytest-tmp','.pytest_cache'}:continue
        require(not path.is_symlink() and not getattr(path.lstat(),'st_file_attributes',0)&1024,'Linked path')
        if path.is_dir() or ('__pycache__' in path.parts and path.suffix=='.pyc'):continue
        require(name in entries or name=='MANIFEST.json','Unexpected payload file')
    for name,e in entries.items():
        p=root/name
        require(p.resolve().is_relative_to(root) and p.is_file() and not p.is_symlink(), 'Missing or unsafe file')
        require(not re.search(r'(?i)supervisor|\.env|graphify|^data/(raw|processed|splits)|\.dcm$|\.pt$|\.pth$|\.gz$|\.npz$|\.zip$|\.pem$|\.ipynb$',name),'Restricted path')
        b=p.read_bytes()
        if p.suffix in {'.md', '.yaml', '.yml', '.csv', '.json', '.toml', '.cff'}:
            require(not re.search(rb'(?i)\b[A-Z]:[/\\][A-Z]',b),'Absolute drive path')
        require(len(b)==e['size_bytes'] and hashlib.sha256(b).hexdigest()==e['sha256'],f'Changed file {name}')
        if p.suffix=='.png':
            require(name.startswith('figures/') and b.startswith(b'\x89PNG'),'Unexpected binary')
            continue
        s=b.decode('utf-8')
        require(not re.search(r'(?i)github_pat_[\w]{15}|ghp_[\w]{18}|AKIA[A-Z0-9]{16}|-----BEGIN \w* ?PRIVATE KEY|[a-z]:[\\/]users[\\/]|github.com/alpha-lacrim/(?:medical-object-detector-benchmark|FROC-CERTIFY-RESEARCH)|[a-f0-9]{8}-(?:[a-f0-9]{4}-){3}[a-f0-9]{12}',s),'Sensitive pattern')
        if p.suffix=='.csv':
            require(not re.search(r'(?i)\b(?:patient_id|image_id|dicom_id|studyinstanceuid)\b',s.splitlines()[0]),'Individual data')
        if p.suffix=='.md':
            for link in re.findall(r'\]\(([^)]+)\)',s):
                if link.startswith(('https://','http://')):continue
                target,_,anchor=link.partition('#')
                f=(p.parent/target).resolve() if target else p
                require(f.is_relative_to(root) and f.is_file(),f'Broken link in {name} to {target}')
                if anchor:
                    anchors=[re.sub(r'[^\w -]','',q.lower()).strip().replace(' ','-') for q in re.findall(r'^#+ (.+)$',f.read_text(encoding='utf-8'),re.M)]
                    require(anchor in anchors,'Missing anchor')
    claims=json.loads((root/'evidence/claims.json').read_bytes())
    require(len(claims)==data['claims'] and len({c['id'] for c in claims})==len(claims),'Claim inventory')
    for c in claims:
        value=evaluate_source(c['source'],root=root,label=c['id'])
        require(abs(value-c['reported'])<=c['tolerance']+1e-15,'Mismatch '+c['id'])
    print('Verified',len(entries),'payload files and',len(claims),'aggregate bindings')
if __name__=='__main__':
    verify(Path(__file__).resolve().parents[1])
