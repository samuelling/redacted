#!/bin/sh
# bundles src/ into app.js
cd "$(dirname "$0")" && NODE_PATH=${V3_MODULES:-/home/claude/work/node/node_modules} ${ESBUILD:-/home/claude/work/node/node_modules/.bin/esbuild} src/main.js --bundle --minify-syntax --minify-whitespace --format=esm --outfile=app.js --log-level=warning && ls -la app.js | awk '{print $5}'
