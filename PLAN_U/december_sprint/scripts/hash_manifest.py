#!/usr/bin/env python3
import argparse, hashlib
from pathlib import Path

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--root", required=True, type=Path)
    p.add_argument("--output", required=True, type=Path)
    a = p.parse_args()
    rows = []
    for f in sorted(x for x in a.root.rglob("*") if x.is_file()):
        rows.append(f"{hashlib.sha256(f.read_bytes()).hexdigest()}  {f.relative_to(a.root).as_posix()}")
    a.output.parent.mkdir(parents=True, exist_ok=True)
    a.output.write_text("\n".join(rows) + "\n", encoding="utf-8")
    print(f"hashed {len(rows)} files")

if __name__ == "__main__":
    main()
