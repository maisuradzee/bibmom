#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SOURCE="$ROOT/noema005_run70_openmp_oversubscription.c"
RAW_OUT="${1:-$ROOT/run70-openmp-raw-2026-11-29.json}"
TIME_OUT="${2:-$ROOT/run70-openmp-time-2026-11-29.txt}"
TMP="$(mktemp -d)"
trap 'rm -rf "$TMP"' EXIT
CC="${CC:-gcc}"
"$CC" -std=c11 -O2 -fopenmp -Wall -Wextra -Werror "$SOURCE" -lm -o "$TMP/benchmark"
/usr/bin/time -v -o "$TIME_OUT" env OMP_DYNAMIC=FALSE "$TMP/benchmark" \
  --repeat-count 250000 --workers 1,2,4,8 --warmups 2 --repetitions 20 > "$RAW_OUT"
