#!/usr/bin/env python3
import hashlib, sys
from pathlib import Path

ROOT = Path("./update-SAT-ALPHA-3-4.7.2")

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

for path in sorted(p for p in ROOT.rglob("*") if p.is_file()):
    rel = path.relative_to(ROOT).as_posix()
    print(f"{sha256(path)}  {rel}")
