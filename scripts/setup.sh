#!/usr/bin/env bash
# setup.sh : installe les outils d'audit DANS LE PROJET, sans rien installer sur le système.
#
#   - Outils Python (semgrep, jsonschema) : environnement uv dans .venv/, verrouillé par uv.lock.
#   - Trivy et OSV-Scanner (binaires Go, absents de PyPI) : release officielle épinglée,
#     SHA256 vérifié contre la valeur ci-dessous, copiée dans .tools/bin/.
#
# .venv/ et .tools/ sont ignorés par git. Pour tout désinstaller : rm -rf .venv .tools
# Usage : scripts/setup.sh
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BIN="$ROOT/.tools/bin"

TRIVY_VERSION="0.76.2"
OSV_VERSION="2.7.1"

info() { printf '\033[36m[setup]\033[0m %s\n' "$*"; }
warn() { printf '\033[33m[warn]\033[0m %s\n' "$*" >&2; }

# --- 1. Environnement Python via uv -----------------------------------------
if ! command -v uv >/dev/null 2>&1; then
  echo "uv est requis : https://docs.astral.sh/uv/getting-started/installation/" >&2
  echo "  (installation utilisateur, sans sudo : curl -LsSf https://astral.sh/uv/install.sh | sh)" >&2
  exit 1
fi
info "uv sync (semgrep, jsonschema → .venv/)"
if [ -f "$ROOT/uv.lock" ]; then
  uv sync --project "$ROOT" --locked
else
  uv sync --project "$ROOT"
fi

# --- 2. Binaires Go épinglés --------------------------------------------------
os="$(uname -s)"; arch="$(uname -m)"
case "$os/$arch" in
  Linux/x86_64)          TRIVY_ASSET="Linux-64bit";  OSV_ASSET="linux_amd64"
                         TRIVY_SHA="bc0fc726e017b8927a62b2d3531d7a84ee01769daf5c99ed866dced54089fdbf"
                         OSV_SHA="fb7dab19a8bd9bbe5c3189f09d4b7ee1820c9553a23bac202648a56efd2f6ee8" ;;
  Linux/aarch64)         TRIVY_ASSET="Linux-ARM64";  OSV_ASSET="linux_arm64"
                         TRIVY_SHA="ab9d51f86e6a5fb936f605faff6b593ac51bc378fff4d3e8b9d58358b9c367c3"
                         OSV_SHA="983d22fbad9724514e3fcc6acc83b5fa64c5ffa6b0d9f510028f22c1b223ff81" ;;
  Darwin/x86_64)         TRIVY_ASSET="macOS-64bit";  OSV_ASSET="darwin_amd64"
                         TRIVY_SHA="e08bb9ea449ecf66c6bfb03cbb8697c503ff33d35fc585c9747e3eaeb7ed4c7b"
                         OSV_SHA="b8420d5485ba792626315f1bf9a5a2046e971d38eea75bf9090c38852dbc3b1b" ;;
  Darwin/arm64)          TRIVY_ASSET="macOS-ARM64";  OSV_ASSET="darwin_arm64"
                         TRIVY_SHA="ae7ea358326960406b703c77b2ac490190797d80b306b5b50c2a27221da0a5b8"
                         OSV_SHA="b22c02877a811c8f78956e8643efa554932b7378f590d13f8e97d4e9448a29f3" ;;
  *) warn "plateforme $os/$arch non prise en charge : Trivy/OSV-Scanner non installés"; exit 0 ;;
esac

sha256() { if command -v sha256sum >/dev/null; then sha256sum "$1"; else shasum -a 256 "$1"; fi | cut -d' ' -f1; }

fetch_verified() { # url sha256 dest
  local url="$1" want="$2" dest="$3" got
  curl -fsSL --retry 2 -o "$dest" "$url"
  got="$(sha256 "$dest")"
  if [ "$got" != "$want" ]; then
    rm -f "$dest"
    echo "SHA256 invalide pour $url (attendu $want, obtenu $got) : abandon" >&2
    exit 1
  fi
}

mkdir -p "$BIN"
tmp="$(mktemp -d)"; trap 'rm -rf "$tmp"' EXIT

if [ -x "$BIN/trivy" ] && "$BIN/trivy" --version 2>/dev/null | grep -q "$TRIVY_VERSION"; then
  info "trivy $TRIVY_VERSION déjà présent"
else
  info "trivy $TRIVY_VERSION → .tools/bin/"
  fetch_verified "https://github.com/aquasecurity/trivy/releases/download/v${TRIVY_VERSION}/trivy_${TRIVY_VERSION}_${TRIVY_ASSET}.tar.gz" \
    "$TRIVY_SHA" "$tmp/trivy.tgz"
  tar -xzf "$tmp/trivy.tgz" -C "$tmp" trivy
  install -m 0755 "$tmp/trivy" "$BIN/trivy"
fi

if [ -x "$BIN/osv-scanner" ] && "$BIN/osv-scanner" --version 2>/dev/null | grep -q "$OSV_VERSION"; then
  info "osv-scanner $OSV_VERSION déjà présent"
else
  info "osv-scanner $OSV_VERSION → .tools/bin/"
  fetch_verified "https://github.com/google/osv-scanner/releases/download/v${OSV_VERSION}/osv-scanner_${OSV_ASSET}" \
    "$OSV_SHA" "$tmp/osv-scanner"
  install -m 0755 "$tmp/osv-scanner" "$BIN/osv-scanner"
fi

info "terminé. Vérification :"
exec "$ROOT/scripts/check_tools.sh"
