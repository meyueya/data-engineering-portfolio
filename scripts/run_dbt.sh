#!/usr/bin/env bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/.." && pwd)
export DBT_PROFILES_DIR="$ROOT/dbt_project"
export DBT_SEND_ANONYMOUS_USAGE_STATS="${DBT_SEND_ANONYMOUS_USAGE_STATS:-false}"
cd "$ROOT/dbt_project"
if [[ -x "$ROOT/.venv/bin/dbt" ]]; then
  DBT="$ROOT/.venv/bin/dbt"
elif command -v dbt >/dev/null 2>&1; then
  DBT=dbt
else
  printf '%s\n' 'No se encontró dbt. Ejecuta bash scripts/setup_env.sh desde el repositorio.' >&2
  exit 1
fi

"$DBT" build
"$DBT" docs generate
