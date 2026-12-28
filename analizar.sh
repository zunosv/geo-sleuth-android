#!/bin/bash
set -eu
cd "$(dirname "$0")"
p=.agents/skills/geo-sleuth/scripts
uv run "$p/doctor.py" || echo 'Revisá los avisos antes de seguir.'
uv run "$p/intake.py" foto.jpg --out-dir intake --no-rev
python3 "$p/board.py" init --photo foto.jpg
echo "Lectura disponible en intake/intake.md"
