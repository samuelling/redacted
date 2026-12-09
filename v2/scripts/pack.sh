#!/bin/sh
# Pack an exported GLB for the web: textures to at most 1024 px (512 for the works and the lawn's models) and WebP,
# geometry meshopt-compressed with 16-bit vertex colour (the baked light lives there).
#   pack.sh GLTF_TRANSFORM IN.glb OUT.glb [lawn|works]
set -e
GT="$1"; IN="$2"; OUT="$3"; T="$(mktemp -d)"
"$GT" resize "$IN" "$T/a.glb" --width 1024 --height 1024 > /dev/null
if [ "$4" = "lawn" ]; then "$GT" resize "$T/a.glb" "$T/b.glb" --width 512 --height 512 --pattern '!(leafy_grass*|asphalt*|gravel*)' > /dev/null; mv "$T/b.glb" "$T/a.glb"; fi
if [ "$4" = "works" ]; then "$GT" resize "$T/a.glb" "$T/b.glb" --width 512 --height 512 > /dev/null; mv "$T/b.glb" "$T/a.glb"; fi
# the works: drop texture coordinates no texture reads (the rooms keep theirs, the lightmaps use them at run time)
if [ "$4" = "works" ]; then "$GT" prune "$T/a.glb" "$T/b.glb" --keep-attributes false --keep-leaves true > /dev/null; mv "$T/b.glb" "$T/a.glb"; fi
"$GT" dedup "$T/a.glb" "$T/d.glb" > /dev/null; mv "$T/d.glb" "$T/a.glb"          # one copy of geometry shared by a kind's colours
"$GT" webp "$T/a.glb" "$T/c.glb" --quality 82 > /dev/null
if [ "$4" = "lawn" ]; then "$GT" meshopt "$T/c.glb" "$OUT" > /dev/null; else "$GT" meshopt "$T/c.glb" "$OUT" --quantize-color 16 > /dev/null; fi
rm -rf "$T"; ls -la "$OUT" | awk '{printf "%s %.1f MB\n", $NF, $5/1e6}'
