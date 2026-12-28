#!/bin/bash
set -eu
cd "$(dirname "$0")"
umask 077
mkdir -p out assets
export PATH="$PWD/out/bin:$PWD/out/node_modules/.bin:$HOME/.local/bin:$PATH"
nohup python3 -u web/server.py >out/web.log 2>&1 </dev/null &
echo "Geo Sleuth SV · https://${CODESPACE_NAME:-localhost}-8765.${GITHUB_CODESPACES_PORT_FORWARDING_DOMAIN:-app.github.dev}"
