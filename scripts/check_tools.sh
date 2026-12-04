#!/usr/bin/env bash
# check_tools.sh : indique quels outils sont disponibles pour l'audit.
# Les outils locaux au projet (.tools/bin, .venv/bin) sont prioritaires sur ceux du système.
# Code de sortie : 0 si les outils indispensables sont là, 1 sinon.
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PATH="$ROOT/.tools/bin:$ROOT/.venv/bin:$PATH"

missing_required=0

# nom | niveau | commande de version | comment l'obtenir
check() {
  local name="$1" level="$2" vcmd="$3" howto="$4" path version
  if path="$(command -v "$name" 2>/dev/null)"; then
    version="$(eval "$vcmd" 2>/dev/null | head -1 | tr -s ' ' | cut -c1-40)"
    case "$path" in "$ROOT"/*) path="./${path#"$ROOT"/}" ;; esac
    printf '  \033[32m✔\033[0m %-12s %-12s %-40s %s\n' "$name" "$level" "${version:-?}" "$path"
  else
    printf '  \033[31m✘\033[0m %-12s %-12s %s\n' "$name" "$level" "→ $howto"
    [ "$level" = "requis" ] && missing_required=1
  fi
  return 0
}

echo "Outils d'audit (requis = l'audit ne tourne pas sans ; recommandé = un axe est dégradé sans) :"
check uv          requis     "uv --version"                 "curl -LsSf https://astral.sh/uv/install.sh | sh   (installation utilisateur, sans sudo)"
check jq          requis     "jq --version"                 "sudo dnf install jq   (déjà présent sur Fedora en général)"
check find        requis     "find --version"               "sudo dnf install findutils"
check du          requis     "du --version"                 "sudo dnf install coreutils"
check claude      requis     "claude --version"             "https://docs.claude.com/claude-code"
check trivy       recommandé "trivy --version"              "scripts/setup.sh   (binaire épinglé dans .tools/bin)"
check semgrep     recommandé "semgrep --version"            "scripts/setup.sh   (uv sync → .venv)"
check osv-scanner optionnel  "osv-scanner --version"        "scripts/setup.sh   (binaire épinglé dans .tools/bin)"
check curl        optionnel  "curl --version"               "sudo dnf install curl   (taille des dépendances npm)"

if [ -x "$ROOT/.venv/bin/python" ] && "$ROOT/.venv/bin/python" -c "import jsonschema" 2>/dev/null; then
  printf '  \033[32m✔\033[0m %-12s %-12s %s\n' "jsonschema" "recommandé" "validation stricte des findings (scripts/report.py)"
else
  printf '  \033[31m✘\033[0m %-12s %-12s %s\n' "jsonschema" "recommandé" "→ scripts/setup.sh   (sinon report.py fait une validation minimale)"
fi

if [ "$missing_required" -ne 0 ]; then
  echo "Il manque des outils requis." >&2
  exit 1
fi
