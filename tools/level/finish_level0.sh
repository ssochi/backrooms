#!/usr/bin/env bash
# After the Cycles bake: denoise every atlas with OIDN, then encode the WebP
# lightmaps + irradiance probe for the web build.
set -euo pipefail
cd "$(dirname "$0")/../.."
BLENDER=${BLENDER:-/opt/blender/blender-4.5.17-linux-x64/blender}
raw=$(ls tools/level/out/bake/level0_c*_*.npy | grep -v '_dn.npy' || true)
todo=()
for f in $raw; do
  dn="${f%.npy}_dn.npy"
  if [ ! -f "$dn" ] || [ "$f" -nt "$dn" ]; then todo+=("$f"); fi
done
if [ ${#todo[@]} -gt 0 ]; then
  "$BLENDER" -b -P tools/blender/denoise_bakes.py -- "${todo[@]}" 2>&1 | grep -E "^\[|Error|error" || true
fi
python3 tools/level/encode_lightmaps.py level0
