#!/usr/bin/env bash
# After build.sh gear.py: put the hand-made proxies (gear.py, PX) in place of the ones the packer thinned.   assets-src/van/proxies.sh
cd "$(dirname "$0")/../.." || exit 1
for f in assets-src/cache/raw/v_*.prx; do n=$(basename "$f"); [ -e "public/assets/models/$n" ] && cp "$f" "public/assets/models/$n" && echo "$n"; done
