#!/usr/bin/env bash
# The models of the vans themselves: one skin for each build (its windows are cut into it) and one cab for each generation and roof. tools/vans.sh [design ids]   Needs designs/*.json (tools/vans.mts).
set -euo pipefail
cd "$(dirname "$0")/.."; n=""; if [ $# -gt 0 ]; then for d in "$@"; do n="$n van_$d"; done; else for f in designs/*.json; do d=$(basename "$f" .json); [ "$d" = index ] || n="$n van_$d"; done; n="$n van_cab_1_s van_cab_1_h van_cab_2_s van_cab_2_h van_cab_2_x van_cab_3_s van_cab_3_h van_cab_3_x"; fi
exec assets-src/van/build.sh van.py $n
