#!/usr/bin/env bash
set -euo pipefail

RUN_ID="${1:-}"
PROFILES_DIR="${2:-examples/profiles}"
OUT_DIR="${3:-out}"

if [[ -z "${RUN_ID}" ]]; then
  echo "Usage: scripts/run_all.sh <RUN_ID> [profiles_dir] [out_dir]"
  echo "Example: scripts/run_all.sh 20251231_213000Z"
  exit 2
fi

echo "== Running batch =="
content_factory batch --profiles-dir "${PROFILES_DIR}" --out "${OUT_DIR}" --run-id "${RUN_ID}"

echo
echo "== Running tests =="
pytest -q

echo
echo "== Batch report preview =="
REPORT="${OUT_DIR}/batch_reports/${RUN_ID}.json"
if [[ -f "${REPORT}" ]]; then
  python - <<PY
import json
from pathlib import Path
p = Path("${REPORT}")
d = json.loads(p.read_text(encoding="utf-8"))
print("run_id:", d.get("run_id"))
print("created_at_utc:", d.get("created_at_utc"))
for it in d.get("items", []):
    gen = it.get("generator") or {}
    mode = gen.get("mode")
    model = gen.get("model")
    ok = it.get("ok")
    prof = it.get("profile")
    outd = it.get("output_dir")
    print(f"- {prof} ok={ok} mode={mode} model={model} out={outd}")
PY
else
  echo "Report not found: ${REPORT}"
fi

echo
echo "== Finder open (optional) =="
# Commenta questa riga se non vuoi aprire Finder ogni volta
open "${OUT_DIR}" >/dev/null 2>&1 || true

echo "Done."
