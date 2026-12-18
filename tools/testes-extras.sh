#!/usr/bin/env bash
# testes-extras.sh — checagens que complementam o portão (tools/verificar.sh):
#
#   1. métricas radon com ratchet (tools/metricas.py): nenhuma função piora no baseline;
#   2. testes de GUI (tests/test_lua_gui.py): pulados, com motivo, quando o Kirigami
#      do sistema não existe.
#
# Rode a cada mudança grande, antes do PR:  tools/testes-extras.sh
# Variável: PYTHON (padrão: python3). Sai com código != 0 no primeiro passo que falhar.
set -euo pipefail

HERE="$(cd "$(dirname "$0")" && pwd)"
RAIZ="$(cd "$HERE/.." && pwd)"
PY="${PYTHON:-python3}"
cd "$RAIZ"
export PYTHONPATH="$RAIZ/src${PYTHONPATH:+:$PYTHONPATH}"
export QT_QPA_PLATFORM="${QT_QPA_PLATFORM:-offscreen}"

echo "== 1/2 métricas radon (ratchet contra tools/metricas-baseline.json)"
"$PY" tools/metricas.py

echo "== 2/2 testes de GUI (Lua)"
"$PY" -m pytest tests/test_lua_gui.py -q -rs -p no:cacheprovider --timeout=120
