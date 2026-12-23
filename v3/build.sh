#!/bin/sh
# bundles src/ into app.js, and stamps index.html so that browsers fetch what has changed
cd "$(dirname "$0")" && NODE_PATH=${V3_MODULES:-/home/claude/work/node/node_modules} ${ESBUILD:-/home/claude/work/node/node_modules/.bin/esbuild} src/main.js --bundle --minify-syntax --minify-whitespace --format=esm --outfile=app.js --log-level=warning && ls -la app.js | awk '{print $5}'
v=$(cat app.js data/*/zone.json data/people/people.json data/files/*.gz data/files/*.json data/files/lawn/* tex/*.webp | sha1sum | cut -c1-8) && sed -i "s/?v=[0-9a-f]*/?v=$v/g" index.html && echo "version $v"
