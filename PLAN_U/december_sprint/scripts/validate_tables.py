#!/usr/bin/env python3
import argparse, json
from pathlib import Path
from cpfe.data_audit import validate_directory

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--data-dir", required=True, type=Path)
    a = p.parse_args()
    result = validate_directory(a.data_dir)
    print(json.dumps(result, indent=2))
    if any(not x["ok"] for x in result):
        raise SystemExit(1)

if __name__ == "__main__":
    main()
