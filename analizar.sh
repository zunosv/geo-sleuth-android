#!/bin/bash
set -eu
cd "$(dirname "$0")"
p=.agents/skills/geo-sleuth/scripts
uv run "$p/doctor.py" || echo 'Revisá los avisos antes de seguir.'
uv run "$p/intake.py" foto.jpg --out-dir intake --no-rev
codex -i foto.jpg 'Usa $geo-sleuth y lee CASO.txt. Ya hay un análisis inicial en intake/. Pedí autorización antes de búsquedas inversas con la foto. Guardá el informe en informe.md.'
