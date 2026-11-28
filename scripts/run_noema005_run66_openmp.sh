#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "\${BASH_SOURCE[0]}")/.." && pwd)"
SOURCE="$ROOT/scripts/noema005_run66_openmp.c"
RAW_OUT="\${1:-$ROOT/data/noema-005/run66-openmp-raw-2026-11-28.json}"
TIME_OUT="\${2:-$ROOT/data/noema-005/run66-openmp-time-2026-11-28.txt}"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
CC="\${CC:-gcc}"
"$CC" -std=c11 -O2 -fopenmp -Wall -Wextra -Werror "$SOURCE" -lm -o "$TMP/benchmark"
/usr/bin/time -v -o "$TIME_OUT" env OMP_DYNAMIC=FALSE "$TMP/benchmark" \
  --repeat-count 250000 --workers 1,2,4 --warmups 2 --repetitions 20 > "$RAW_OUT"
