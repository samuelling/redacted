#!/bin/sh
# Put one exported set of rooms into v2/data: pack the two GLBs, copy the JSON and the rooms' lightmaps, then take the
# file number off any object whose photograph is refused or has someone in it (the lists are private; see README).
#   publish.sh GLTF_TRANSFORM WEB_DIR SET RESEARCH_DIR      SET is floor, ground, second, third, basement or sub
set -e
GT="$1"; WEB="$2"; SET="$3"; RES="$4"; HERE="$(cd "$(dirname "$0")" && pwd)"; DATA="$HERE/../data"
W=$([ "$SET" = floor ] && echo works || echo ${SET}_works)
sh "$HERE/pack.sh" "$GT" "$WEB/$SET.glb" "$DATA/$SET.glb"; sh "$HERE/pack.sh" "$GT" "$WEB/$W.glb" "$DATA/$W.glb" works
cp "$WEB/$SET.json" "$DATA/$SET.json"
for r in $(python3 -c "import json,sys; print(' '.join(json.load(open(sys.argv[1]))['rooms']))" "$WEB/$SET.json"); do [ -f "$WEB/lm_$r.jpg" ] && cp "$WEB/lm_$r.jpg" "$DATA/"; done
python3 "$HERE/strip_refused.py" "$RES/safety_filtered.json" "$DATA/$SET.json"; python3 "$HERE/gallery.py" "$DATA/gallery.json" "$DATA/$SET.json"
