#!/bin/bash
set -eu
mkdir -p out assets
python3 prepare.py
unzip -oq assets/agent.zip -d out/caso
python3 -m pip install --user uv
export PATH="$HOME/.local/bin:$PATH"
npm install -g @openai/codex
uvx playwright install --with-deps chromium
echo "En la terminal ejecutá bash iniciar.sh"
