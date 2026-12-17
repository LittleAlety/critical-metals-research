#!/bin/bash
echo "=== job logs ==="
ls -la ~/project/opt_Lu_LI-*.out ~/project/opt_Lu_LII-*.out ~/project/opt_La_LI-*.out ~/project/opt_La_LII-*.out 2>/dev/null
for f in ~/project/opt_Lu_LI-*.out ~/project/opt_Lu_LII-*.out ~/project/opt_La_LI-*.out ~/project/opt_La_LII-*.out; do
  echo "=== $f ==="
  tail -5 "$f" 2>/dev/null
done
echo "=== v9 ls ==="
ls -la ~/project/u405_v9/ 2>/dev/null | grep -E 'out|xyz|inp|sbatch' | head -40
