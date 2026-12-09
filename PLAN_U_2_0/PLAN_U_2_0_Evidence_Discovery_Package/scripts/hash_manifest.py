#!/usr/bin/env python3
import argparse, hashlib
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument("--root",type=Path,required=True)
p.add_argument("--output",type=Path,required=True)
a=p.parse_args()
rows=[]
for f in sorted(x for x in a.root.rglob("*") if x.is_file() and x != a.output):
    rows.append(f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.relative_to(a.root).as_posix()}")
a.output.parent.mkdir(parents=True,exist_ok=True)
a.output.write_text("\n".join(rows)+"\n",encoding="utf-8")
print(f"hashed {len(rows)} files")
