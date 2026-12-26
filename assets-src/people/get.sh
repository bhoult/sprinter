#!/usr/bin/env bash
# Fetch what people.py reads: MakeHuman's body data (from the MPFB add-on) and its system assets, both CC0.   assets-src/people/get.sh
set -e; cd "$(dirname "$0")/../.."; M=assets-src/cache/mh; mkdir -p $M/mpfb $M/sys; T=$(mktemp -d)
curl -fL -o "$T/mpfb.zip" https://github.com/makehumancommunity/mpfb2/archive/refs/heads/master.zip
curl -fL -o "$T/sys.zip" https://files2.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip
unzip -q "$T/mpfb.zip" -d "$T/a"; cp -r "$T"/a/*/. $M/mpfb/; unzip -q "$T/sys.zip" -d $M/sys; rm -r "$T"
