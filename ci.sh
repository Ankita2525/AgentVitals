#!/usr/bin/env bash
set -euo pipefail
for phase in phase2b phase2c phase3a; do
  shasum -a 256 -c "evidence/$phase/protocol.sha256"
  shasum -a 256 -c "evidence/$phase/manifest.sha256" >/dev/null
  echo "$phase evidence verified"
done
python -m unittest discover -s tests -v
python regressions.py
python analyze_c.py
python verify_c.py
python verify_judge.py
python safety_study.py verify
npm --prefix frontend run build
