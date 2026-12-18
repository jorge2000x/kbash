#!/usr/bin/env bash
# Portão único de verificação do core. Para no primeiro erro.
#
#   tools/verificar.sh                 # portão completo, mutmut incluso
#   PULAR_MUTMUT=1 tools/verificar.sh  # sem o passo 5 (mutmut é opcional no CI)
#   BASE=HEAD~3 tools/verificar.sh     # base usada só no cálculo de mutmut incremental
#
# Requer: pip install -e ".[dev]" (ruff, pyright, pytest, hypothesis, icontract,
# crosshair-tool, mutmut). PYTHON aponta o interpretador (padrão: python3).
set -euo pipefail

cd "$(dirname "$0")/.."
PY="${PYTHON:-python3}"
BASE="${BASE:-origin/main}"
export PYTHONNOUSERSITE=1 QT_QPA_PLATFORM=offscreen

# funções puras que o crosshair analisa
CROSSHAIR_ALVOS=(
    kbash.lua.diff.operations
)

echo "== 1/6 ruff (repositório inteiro)"
"$PY" -m ruff check .

echo "== 2/6 pyright (core + lua + cli + startup)"
"$PY" -m pyright --pythonpath "$(command -v "$PY")"

echo "== 3/6 pytest (a GUI exige Kirigami e display)"
"$PY" -m pytest tests/ -q --ignore=tests/test_lua_gui.py

echo "== 4/6 crosshair (funções puras, tempo limitado por condição)"
(cd src && "$PY" -m crosshair check "${CROSSHAIR_ALVOS[@]}" \
    --per_condition_timeout 8 --per_path_timeout 2)

echo "== 5/6 shellcheck (scripts tools/*.sh)"
if command -v shellcheck >/dev/null 2>&1; then
    shellcheck tools/*.sh
else
    echo "shellcheck não instalado; pulando (instale com: apt install shellcheck)"
fi

if [ "${PULAR_MUTMUT:-0}" = "1" ]; then
    echo "== 6/6 mutmut: pulado (PULAR_MUTMUT=1; ver a job opcional no CI)"
    echo "verificação ok (sem mutmut)"
    exit 0
fi
echo "== 6/6 mutmut (módulos críticos; sobrevivente é falha)"
"$PY" -m mutmut run
SOBREVIVENTES=$("$PY" -m mutmut results | grep -cE "survived|no tests" || true)
if [ "$SOBREVIVENTES" -ne 0 ]; then
    echo "falha: $SOBREVIVENTES mutante(s) sobreviveram. Veja: mutmut results / mutmut show <id>" >&2
    echo "Mutante equivalente? Marque com '# pragma: no mutate' e o motivo." >&2
    exit 1
fi
echo "verificação ok"
