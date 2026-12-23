#!/bin/sh
set -eu
cd "$(dirname "$0")/.."
export MPLBACKEND=Agg PYTHONDONTWRITEBYTECODE=1
python -m pip check
python - <<'PY'
import hashlib, pathlib
for line in pathlib.Path("data/checksums.sha256").read_text().splitlines():
    expected, path = line.split(maxsplit=1)
    if hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest() != expected:
        raise SystemExit(f"Données modifiées : {path}")
PY
python -m pytest -q
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp -R data src tests "$tmp/"
cp reports/final_evaluation.csv "$tmp/expected.csv"
cd "$tmp"
export MPLCONFIGDIR="$tmp/mpl"
python -m src.train_model
python -m src.calibrate
python src/evaluate.py
python -m src.final_evaluation
python -m src.evaluate_indirect
python -m pytest -q
python - <<'PY'
import pandas as pd
def scores(path):
    return pd.read_csv(path).drop(columns=["Latence moyenne (ms)"])
pd.testing.assert_frame_equal(scores("expected.csv"), scores("reports/final_evaluation.csv"))
print("Résultats reproduits pour les trois méthodes, hors latence.")
PY
