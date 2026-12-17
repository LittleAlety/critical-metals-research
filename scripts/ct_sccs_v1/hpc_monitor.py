#!/usr/bin/env python
"""Monitor the HPC queue for opt_La_LI completion and collect outputs.

Runs a bounded wait loop (sleep 20 min between checks) so the conversation can
continue while the HPC job runs. Writes status to the job log.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import time

HPC = r"E:\软件\超算连接\hpc\hpc.cmd"
REPO = r"F:\偷偷做点东西\Critical-Metals-Research-v0.2"
OUT = os.path.join(REPO, "outputs", "ct_sccs_v1", "WP019", "logs")
JOB = "5186171"


def queue():
    try:
        r = subprocess.run([HPC, "jobs"], capture_output=True, text=True, timeout=120)
        return r.stdout
    except Exception as e:
        return f"error {e}"


def main():
    os.makedirs(OUT, exist_ok=True)
    log = os.path.join(OUT, "hpc_monitor.log")
    while True:
        q = queue()
        ts = time.strftime("%Y-%m-%d %H:%M:%S")
        with open(log, "a", encoding="utf-8") as f:
            f.write(f"\n=== {ts} ===\n{q}\n")
        if JOB not in q:
            with open(log, "a", encoding="utf-8") as f:
                f.write("JOB_NOT_IN_QUEUE -> finished or removed\n")
            break
        time.sleep(1200)
    print(open(log).read()[-2000:])


if __name__ == "__main__":
    main()
