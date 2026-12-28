#!/bin/bash
set -eu
mkdir -p out assets
echo 'Verificando Geo Sleuth'
python3 prepare.py
unzip -oq assets/agent.zip -d out/caso
echo 'Preparando Python y Codex'
if ! command -v uv >/dev/null; then
  python3 -m venv out/python
  out/python/bin/pip install uv
  mkdir -p out/bin
  ln -sf "$PWD/out/python/bin/uv" out/bin/uv
  ln -sf "$PWD/out/python/bin/uvx" out/bin/uvx
fi
export PATH="$PWD/out/bin:$PWD/out/node_modules/.bin:$PATH"
if ! command -v codex >/dev/null; then npm install --prefix out --no-audit --no-fund @openai/codex; fi
codex --version
echo 'Preparando Chromium para las búsquedas'
if ! uvx playwright install --with-deps chromium; then uvx playwright install chromium; fi
echo 'Comprobando herramientas'
uv run out/caso/.agents/skills/geo-sleuth/scripts/doctor.py --json >out/estado.json || echo 'Revisar herramientas opcionales'
