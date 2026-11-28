#!/usr/bin/env bash
set -euo pipefail
REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
SOURCE="$REPO_ROOT/scripts/noema005_run70_openmp_oversubscription.c"
# Keep the frozen Run 70 artifact immutable. Re-runs go to a separate default path.
RAW_GZ_OUT="${1:-$REPO_ROOT/data/noema-005/raw/run70-openmp-rerun.json.gz}"
TIME_OUT="${2:-$REPO_ROOT/data/noema-005/run70-openmp-rerun-time.txt}"
mkdir -p "$(dirname "$RAW_GZ_OUT")" "$(dirname "$TIME_OUT")"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
CC="${CC:-gcc}"
"$CC" -std=c11 -O2 -fopenmp -Wall -Wextra -Werror "$SOURCE" -lm -o "$TMP/benchmark"
/usr/bin/time -v -o "$TIME_OUT" env OMP_DYNAMIC=FALSE "$TMP/benchmark" \
  --repeat-count 250000 --workers 1,2,4,8 --warmups 2 --repetitions 20 > "$TMP/raw.json"
gzip -9 -c "$TMP/raw.json" > "$RAW_GZ_OUT"
