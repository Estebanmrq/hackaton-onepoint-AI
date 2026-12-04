#!/usr/bin/env bash
# scan.sh <chemin_du_depot>
#
# Variable optionnelle : AUDIT_MODEL="Gemini 3 Pro" (agent / modèle qui fait l'audit, texte libre).
# Elle est enregistrée dans scan_meta.json, puis affichée par l'interface et dans le rapport.
# Utile quand l'audit est lancé hors de l'interface (Gemini CLI, Antigravity, claude -p…).
#
# Lance les scanners déterministes sur le dépôt cible et écrit leurs sorties dans raw/<audit>/,
# où <audit> est le nom du dossier cible (ex. audit-finale) :
#   scan_meta.json        cible, date, commit, outils lancés / absents / en échec
#   trivy.json            Trivy : vulnérabilités des dépendances (lockfiles, tous langages) + secrets
#   semgrep.json          Semgrep --config auto : SAST
#   osv.json              OSV-Scanner (s'il est présent)
#   osv_manifest.json     API OSV interrogée avec les versions des package.json SANS lockfile
#                         (cas où Trivy et OSV-Scanner ne voient aucune dépendance)
#   a11y_files.txt        fichiers d'interface à analyser par l'agent a11y
#   green_inventory.json  images lourdes, dépendances lourdes, fichiers par extension
#
# Un outil absent ou en échec produit un warning, et le script continue.
# Démarre un nouvel audit de cette cible : raw/<audit>/ et results/<audit>/ sont remis à zéro
# (les audits des autres cibles sont conservés). L'audit précédent, ses correctifs et sa critique
# sont d'abord archivés dans history/ (scripts/archive.py) : commiter history/ avec results/.
# Dernière ligne de sortie : AUDIT_NAME=<audit>.
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# Outils locaux au projet (scripts/setup.sh) prioritaires sur ceux du système
export PATH="$ROOT/.tools/bin:$ROOT/.venv/bin:$PATH"

info() { printf '\033[36m[scan]\033[0m %s\n' "$*" >&2; }
warn() { printf '\033[33m[warn]\033[0m %s\n' "$*" >&2; }
have() { command -v "$1" >/dev/null 2>&1; }

if [ $# -lt 1 ] || [ ! -d "$1" ]; then
  echo "usage: $0 <chemin_du_depot>   ('${1:-}' n'est pas un dossier)" >&2
  exit 2
fi
if ! have jq; then echo "jq est requis (voir scripts/check_tools.sh)" >&2; exit 2; fi

TARGET="$(cd "$1" && pwd)"
# Chemin affiché/commité : relatif au projet si la cible est dedans (évite de publier /home/...)
case "$TARGET" in
  "$ROOT"/*) TARGET_LABEL="${TARGET#"$ROOT"/}" ;;
  *)         TARGET_LABEL="$TARGET" ;;
esac

AUDIT_NAME="$(basename "$TARGET" | tr -c 'A-Za-z0-9._\n-' '_')"
RAW="$ROOT/raw/$AUDIT_NAME"
RESULTS="$ROOT/results/$AUDIT_NAME"
mkdir -p "$RAW" "$RESULTS"
# L'audit précédent de cette cible part dans history/ avant d'être effacé (rien n'est perdu en relançant)
if [ -f "$RAW/scan_meta.json" ]; then
  if have uv; then
    (cd "$ROOT" && uv run --quiet scripts/archive.py "$AUDIT_NAME") || warn "archivage de l'audit précédent en échec : il sera écrasé"
  elif have python3; then
    python3 "$ROOT/scripts/archive.py" "$AUDIT_NAME" || warn "archivage de l'audit précédent en échec : il sera écrasé"
  else
    warn "ni uv ni python3 : l'audit précédent n'est pas archivé"
  fi
fi
rm -f "$RAW"/*.json "$RAW"/*.txt "$RAW"/*.log "$RESULTS"/*.json "$RESULTS"/*.md
# Les correctifs proposés dépendent des findings : un nouvel audit les invalide
rm -rf "$RESULTS/fixes" "$ROOT/.fixes/$AUDIT_NAME" "$ROOT/.fixes/$AUDIT_NAME.meta.json"

# --- Périmètre (cf. CLAUDE.md §4) --------------------------------------------
EXCLUDED_DIRS=(.git node_modules vendor bower_components test tests __tests__ spec e2e cypress coverage .venv venv __pycache__)
# Pour l'a11y, on écarte aussi les sorties de build (doublons générés)
A11Y_EXTRA_EXCLUDED=(dist build out .next .nuxt)

# build_prune <nom_tableau> <dossiers…> → expression find : \( -type d \( -name a -o -name b \) \) -prune -o
build_prune() {
  local -n _out="$1"; shift
  local d
  _out=( \( -type d \( )
  for d in "$@"; do _out+=( -name "$d" -o ); done
  _out[${#_out[@]}-1]=')'
  _out+=( \) -prune -o )
}
build_prune PRUNE      "${EXCLUDED_DIRS[@]}"
build_prune PRUNE_A11Y "${EXCLUDED_DIRS[@]}" "${A11Y_EXTRA_EXCLUDED[@]}"

# src_find <prédicats…> : fichiers de la cible hors dossiers exclus, chemins relatifs
src_find()  { (cd "$TARGET" && find . "${PRUNE[@]}"      -type f "$@"); }
a11y_find() { (cd "$TARGET" && find . "${PRUNE_A11Y[@]}" -type f "$@"); }

declare -A TOOL_STATUS TOOL_VERSION
tool_version() { "$@" 2>/dev/null | head -1 | sed -E 's/^(Version: |osv-scanner version: )//'; }

info "cible : $TARGET_LABEL → raw/$AUDIT_NAME/, results/$AUDIT_NAME/"

# --- Sécurité : Trivy ----------------------------------------------------------
if have trivy; then
  TOOL_VERSION[trivy]="$(tool_version trivy --version)"
  info "trivy fs (vulnérabilités des dépendances + secrets)…"
  skip=(); for d in "${EXCLUDED_DIRS[@]}"; do skip+=(--skip-dirs "**/$d"); done
  # Les devDependencies npm sont exclues par défaut par Trivy (cf. --include-dev-deps)
  if (cd "$TARGET" && trivy fs --scanners vuln,secret --format json --output "$RAW/trivy.json" \
        --quiet --timeout 10m "${skip[@]}" .) 2>"$RAW/trivy.log"; then
    TOOL_STATUS[trivy]="ok"; rm -f "$RAW/trivy.log"
    info "  → raw/$AUDIT_NAME/trivy.json ($(jq '[.Results[]?.Vulnerabilities[]?] | length' "$RAW/trivy.json") vulnérabilités, $(jq '[.Results[]?.Secrets[]?] | length' "$RAW/trivy.json") secrets)"
  else
    TOOL_STATUS[trivy]="failed"; warn "trivy a échoué (voir raw/$AUDIT_NAME/trivy.log), on continue"
  fi
else
  TOOL_STATUS[trivy]="missing"; warn "trivy absent : pas d'analyse des dépendances ni des secrets (lance scripts/setup.sh)"
fi

# --- Sécurité : Semgrep --------------------------------------------------------
if have semgrep; then
  TOOL_VERSION[semgrep]="$(tool_version semgrep --version)"
  info "semgrep --config auto…"
  exc=(); for d in "${EXCLUDED_DIRS[@]}"; do exc+=(--exclude "$d"); done
  (cd "$TARGET" && semgrep scan --config auto --json --output "$RAW/semgrep.json" --quiet \
      --timeout 30 "${exc[@]}" .) 2>"$RAW/semgrep.log"
  rc=$?
  if [ -s "$RAW/semgrep.json" ] && jq -e '.results' "$RAW/semgrep.json" >/dev/null 2>&1; then
    TOOL_STATUS[semgrep]="ok"; [ $rc -eq 0 ] && rm -f "$RAW/semgrep.log"
    info "  → raw/$AUDIT_NAME/semgrep.json ($(jq '.results | length' "$RAW/semgrep.json") résultats, $(jq '.errors | length' "$RAW/semgrep.json") erreurs)"
  else
    TOOL_STATUS[semgrep]="failed"; warn "semgrep a échoué (code $rc, voir raw/$AUDIT_NAME/semgrep.log), on continue"
  fi
else
  TOOL_STATUS[semgrep]="missing"; warn "semgrep absent : pas de SAST (lance scripts/setup.sh)"
fi

# --- Sécurité : OSV-Scanner (optionnel) ---------------------------------------
if have osv-scanner; then
  TOOL_VERSION[osv-scanner]="$(tool_version osv-scanner --version)"
  info "osv-scanner…"
  # --no-ignore : sinon OSV applique le .gitignore du projet d'audit (qui exclut target/) et ne voit rien.
  # Attention : OSV ne distingue pas les devDependencies (Trivy, lui, les exclut).
  (cd "$TARGET" && osv-scanner scan source --recursive --no-ignore --format json --output-file "$RAW/osv.json" .) 2>"$RAW/osv.log"
  rc=$?
  # 0 = aucune vulnérabilité, 1 = vulnérabilités trouvées, 128 = aucun manifeste trouvé
  case $rc in
    0|1)  TOOL_STATUS[osv-scanner]="ok"; rm -f "$RAW/osv.log"
          # OSV écrit des chemins absolus : on les rend relatifs à la cible (comme Trivy et Semgrep)
          jq --arg p "$TARGET/" 'walk(if type == "string" and startswith($p) then ltrimstr($p) else . end)' \
            "$RAW/osv.json" > "$RAW/osv.json.tmp" && mv "$RAW/osv.json.tmp" "$RAW/osv.json"
          info "  → raw/$AUDIT_NAME/osv.json ($(jq '[.results[]?.packages[]?.vulnerabilities[]?] | length' "$RAW/osv.json" 2>/dev/null || echo '?') vulnérabilités)" ;;
    128)  TOOL_STATUS[osv-scanner]="no-manifest"; rm -f "$RAW/osv.log"; info "  osv-scanner : aucun manifeste de dépendances" ;;
    *)    TOOL_STATUS[osv-scanner]="failed"; warn "osv-scanner a échoué (code $rc, voir raw/$AUDIT_NAME/osv.log), on continue" ;;
  esac
else
  TOOL_STATUS[osv-scanner]="missing"; info "osv-scanner absent (optionnel), ignoré"
fi

# --- Sécurité : API OSV pour les package.json sans lockfile ---------------------
# Sans lockfile, Trivy et OSV-Scanner ne résolvent aucune version npm. On interroge l'API OSV
# avec la version écrite dans package.json (version exacte, ou version minimale du range).
osv_api_scan() {
  local mf dir l manifests=() out='[]' pkgs query resp ids details d id
  while IFS= read -r mf; do
    dir="$(dirname "$mf")"
    for l in package-lock.json npm-shrinkwrap.json yarn.lock pnpm-lock.yaml; do
      [ -f "$TARGET/$dir/$l" ] && continue 2
    done
    manifests+=("$mf")
  done < <(src_find -name package.json -printf '%P\n')
  if [ ${#manifests[@]} -eq 0 ]; then TOOL_STATUS[osv-api]="not-needed"; return; fi
  if ! have curl; then TOOL_STATUS[osv-api]="missing"; warn "curl absent : dépendances sans lockfile non vérifiées"; return; fi
  info "API OSV (package.json sans lockfile : ${manifests[*]})…"
  TOOL_STATUS[osv-api]="ok"
  for mf in "${manifests[@]}"; do
    pkgs="$(jq -c '[.dependencies // {} | to_entries[] | {name: .key, spec: (.value | tostring)}
      | . + {version: ((.spec | capture("(?<v>[0-9]+\\.[0-9]+\\.[0-9]+)").v) // null),
             pinned: (.spec | test("^=?[0-9]+\\.[0-9]+\\.[0-9]+$"))}
      | select(.version)]' "$TARGET/$mf" 2>/dev/null)" || continue
    [ "$(jq length <<<"$pkgs")" -gt 0 ] || continue
    query="$(jq -c '{queries: [.[] | {package: {name, ecosystem: "npm"}, version}]}' <<<"$pkgs")"
    if ! resp="$(curl -fsS --max-time 30 -H 'Content-Type: application/json' -d "$query" https://api.osv.dev/v1/querybatch)"; then
      TOOL_STATUS[osv-api]="failed"; warn "API OSV injoignable pour $mf, on continue"; continue
    fi
    pkgs="$(jq -c --argjson r "$resp" 'to_entries | map(.value + {ids: [$r.results[.key].vulns[]?.id]})' <<<"$pkgs")"
    details='{}'
    for id in $(jq -r '[.[].ids[]] | unique[]' <<<"$pkgs"); do
      d="$(curl -fsS --max-time 15 "https://api.osv.dev/v1/vulns/$id" 2>/dev/null | jq -c '{id, aliases: (.aliases // []),
            summary: (.summary // (.details // "")[:200]), severity: (.database_specific.severity // null),
            cvss_vector: ([.severity[]?.score] | first // null),
            affected: [.affected[]? | {name: .package.name, fixed: [.ranges[]?.events[]? | .fixed // empty]}]}' 2>/dev/null)" || continue
      [ -n "$d" ] && details="$(jq -c --arg id "$id" --argjson d "$d" '. + {($id): $d}' <<<"$details")"
    done
    out="$(jq -c --arg mf "$mf" --argjson p "$pkgs" --argjson det "$details" '. + [{manifest: $mf, lockfile: false, packages: [
      $p[] | . as $pk | {name, spec, version_queried: .version, pinned,
        vulns: [.ids[] | $det[.] // {id: .} | {id, aliases, summary, severity, cvss_vector,
                 fixed: ([.affected[]? | select(.name == $pk.name) | .fixed[]] | unique)}]}
      | select(.vulns | length > 0)]}]' <<<"$out")"
  done
  jq -n --argjson m "$out" '{source: "api.osv.dev",
    note: "package.json sans lockfile : version_queried = version exacte si pinned, sinon version MINIMALE du range. Sans lockfile, npm install prend la plus récente du range : si fixed est dans le range, seule une installation existante est exposée.",
    manifests: $m}' > "$RAW/osv_manifest.json"
  info "  → raw/$AUDIT_NAME/osv_manifest.json ($(jq '[.manifests[].packages[]] | length' "$RAW/osv_manifest.json") paquets vulnérables, $(jq '[.manifests[].packages[].vulns[]] | length' "$RAW/osv_manifest.json") vulnérabilités)"
}
osv_api_scan

# --- Accessibilité : fichiers d'interface (analyse statique, sans lancer le site) ---
a11y_find \( -iname '*.html' -o -iname '*.htm' -o -name '*.jsx' -o -name '*.tsx' -o -name '*.vue' \
             -o -name '*.svelte' -o -name '*.ejs' -o -name '*.hbs' -o -name '*.erb' -o -name '*.twig' \) \
          ! -name '*.min.*' -printf '%P\n' | LC_ALL=C sort > "$RAW/a11y_files.txt"
TOOL_STATUS[a11y-inventory]="ok"
info "  → raw/$AUDIT_NAME/a11y_files.txt ($(wc -l < "$RAW/a11y_files.txt") fichiers d'interface)"

# --- Green IT : inventaire ------------------------------------------------------
info "inventaire green IT…"

# Images > 200 Ko (taille exacte en octets)
IMG_PRED=( \( -iname '*.png' -o -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.gif' -o -iname '*.bmp'
             -o -iname '*.tif' -o -iname '*.tiff' -o -iname '*.webp' -o -iname '*.avif' -o -iname '*.svg' -o -iname '*.ico' \) )
heavy_images="$(src_find "${IMG_PRED[@]}" -size +204800c -printf '%s\t%P\n' | sort -rn | jq -R -s '
  [split("\n")[] | select(length > 0) | split("\t")
   | {file: .[1], size_bytes: (.[0] | tonumber), size_kb: ((.[0] | tonumber) / 1024 | floor),
      format: (.[1] | ascii_downcase | split(".") | last)}]')"
images_summary="$(src_find "${IMG_PRED[@]}" -printf '%s\t%f\n' | jq -R -s '
  [split("\n")[] | select(length > 0) | split("\t") | {size: (.[0] | tonumber), fmt: (.[1] | ascii_downcase | split(".") | last)}]
  | {count: length, total_kb: ((map(.size) | add // 0) / 1024 | floor),
     by_format: (group_by(.fmt) | map({key: .[0].fmt, value: length}) | from_entries)}')"

# JS/CSS > 100 Ko : bundles potentiellement non minifiés (beaucoup de lignes = non minifié)
large_js_css="$(src_find \( -name '*.js' -o -name '*.mjs' -o -name '*.css' \) -size +102400c -printf '%s\t%P\n' \
  | sort -rn | head -30 | while IFS=$'\t' read -r size path; do
      printf '%s\t%s\t%s\n' "$size" "$(wc -l < "$TARGET/$path")" "$path"
    done | jq -R -s '
  [split("\n")[] | select(length > 0) | split("\t")
   | (.[0] | tonumber) as $s | ([(.[1] | tonumber), 1] | max) as $l
   | {file: .[2], size_kb: ($s / 1024 | floor), lines: $l, avg_line_length: ($s / $l | floor),
      minified_guess: (($s / $l) > 300), name_says_min: (.[2] | test("[.-]min[.]"))}]')"

# Nombre de fichiers par extension
ext_counts="$(src_find -printf '%f\n' | awk '{n=$0; sub(/^\./,"",n); k=split(n,a,"."); print (k>1 ? tolower(a[k]) : "(sans extension)")}' \
  | sort | uniq -c | sort -rn | jq -R -s '
  [split("\n")[] | select(length > 0) | capture("^ *(?<n>[0-9]+) (?<ext>.+)$") | {key: .ext, value: (.n | tonumber)}] | from_entries')"
total_files="$(src_find -printf '.' | wc -c)"
total_kb="$(du -sk --exclude=.git --exclude=node_modules "$TARGET" 2>/dev/null | cut -f1)"

# Dépendances les plus lourdes (npm : dependencies de production uniquement)
# Taille mesurée dans node_modules si présent, sinon "unpackedSize" du registre npm.
HEAVY_HINTS='{
  "moment": "dayjs, date-fns ou Intl natif", "moment-timezone": "Intl.DateTimeFormat natif",
  "lodash": "fonctions natives ou imports ciblés (lodash-es)", "underscore": "fonctions natives",
  "jquery": "API DOM natives (querySelector, fetch)", "request": "fetch natif (Node 18+)",
  "axios": "fetch natif", "bluebird": "Promise natives", "async": "async/await natif",
  "core-js": "cibler les navigateurs (browserslist) pour limiter les polyfills",
  "rxjs": "à justifier si usage minimal", "aws-sdk": "@aws-sdk/client-* (SDK v3 modulaire)",
  "mathjs": "Math natif si usage simple", "bootstrap": "CSS ciblé / purge des classes inutilisées"}'
deps_json='[]'; deps_source="none"; dev_count=0; prod_count=0
if [ -f "$TARGET/package.json" ] && jq -e . "$TARGET/package.json" >/dev/null 2>&1; then
  prod_count="$(jq '.dependencies // {} | length' "$TARGET/package.json")"
  dev_count="$(jq '.devDependencies // {} | length' "$TARGET/package.json")"
  lock="$TARGET/package-lock.json"
  rows=""
  while IFS=$'\t' read -r name spec; do
    [ -n "$name" ] || continue
    size=""; version=""
    if [ -d "$TARGET/node_modules/$name" ]; then
      deps_source="node_modules"
      size=$(( $(du -sk "$TARGET/node_modules/$name" | cut -f1) * 1024 ))
    else
      [ -f "$lock" ] && version="$(jq -r --arg n "$name" '.packages["node_modules/" + $n].version // .dependencies[$n].version // empty' "$lock" 2>/dev/null)"
      [ -n "$version" ] || version="$(grep -oE '[0-9]+\.[0-9]+\.[0-9]+' <<<"$spec" | head -1)"
      [ -n "$version" ] || version="latest"
      if have curl; then
        deps_source="npm-registry"
        size="$(curl -fsS --max-time 5 "https://registry.npmjs.org/${name/\//%2f}/$version" 2>/dev/null | jq -r '.dist.unpackedSize // empty' 2>/dev/null)"
      fi
    fi
    rows+="$name"$'\t'"$spec"$'\t'"$version"$'\t'"${size:-}"$'\n'
  done < <(jq -r '.dependencies // {} | to_entries[] | "\(.key)\t\(.value)"' "$TARGET/package.json")
  deps_json="$(printf '%s' "$rows" | jq -R -s --argjson hints "$HEAVY_HINTS" '
    [split("\n")[] | select(length > 0) | split("\t")
     | {name: .[0], spec: .[1], version: (if .[2] == "" then null else .[2] end),
        size_kb: (if .[3] == "" then null else (.[3] | tonumber / 1024 | floor) end),
        known_heavy_alternative: $hints[.[0]]}]
    | sort_by(-(.size_kb // -1)) | .[:15]')"
fi
other_manifests="$(src_find \( -name requirements.txt -o -name pyproject.toml -o -name Pipfile -o -name composer.json \
  -o -name pom.xml -o -name build.gradle -o -name go.mod -o -name Gemfile -o -name Cargo.toml \) -printf '%P\n' | jq -R -s 'split("\n") | map(select(length > 0))')"

jq -n \
  --arg target "$TARGET_LABEL" \
  --argjson heavy_images "$heavy_images" \
  --argjson images_summary "$images_summary" \
  --argjson large_js_css "$large_js_css" \
  --argjson ext_counts "$ext_counts" \
  --argjson total_files "${total_files:-0}" \
  --argjson total_kb "${total_kb:-0}" \
  --argjson deps "$deps_json" \
  --arg deps_source "$deps_source" \
  --argjson prod_count "$prod_count" \
  --argjson dev_count "$dev_count" \
  --argjson other_manifests "$other_manifests" \
  '{
    target: $target,
    thresholds: {heavy_image_bytes: 204800, large_js_css_bytes: 102400},
    repo: {total_files: $total_files, total_kb: $total_kb},
    heavy_images: $heavy_images,
    images_summary: $images_summary,
    large_js_css: $large_js_css,
    dependencies: {
      ecosystem: "npm", size_source: $deps_source,
      production_count: $prod_count, dev_count: $dev_count,
      heaviest: $deps,
      note: "Tailles npm uniquement (dependencies de production). Autres écosystèmes listés sans taille."
    },
    other_manifests: $other_manifests,
    files_by_extension: $ext_counts
  }' > "$RAW/green_inventory.json"
TOOL_STATUS[green-inventory]="ok"
info "  → raw/$AUDIT_NAME/green_inventory.json ($(jq '.heavy_images | length' "$RAW/green_inventory.json") images > 200 Ko, $(jq '.dependencies.heaviest | length' "$RAW/green_inventory.json") dépendances mesurées)"

# --- Métadonnées ---------------------------------------------------------------
commit="$(git -C "$TARGET" rev-parse --short HEAD 2>/dev/null || true)"
remote="$(git -C "$TARGET" config --get remote.origin.url 2>/dev/null || true)"
tools_json="$(for t in trivy semgrep osv-scanner osv-api a11y-inventory green-inventory; do
  jq -n --arg n "$t" --arg s "${TOOL_STATUS[$t]:-missing}" --arg v "${TOOL_VERSION[$t]:-}" \
    '{key: $n, value: {status: $s, version: (if $v == "" then null else $v end)}}'
done | jq -s 'from_entries')"
jq -n --arg audit "$AUDIT_NAME" --arg target "$TARGET_LABEL" --arg commit "$commit" --arg remote "$remote" \
  --arg at "$(date -u +%Y-%m-%dT%H:%M:%SZ)" --argjson tools "$tools_json" --arg model "${AUDIT_MODEL:-}" \
  --argjson excluded "$(printf '%s\n' "${EXCLUDED_DIRS[@]}" | jq -R -s 'split("\n") | map(select(length > 0))')" \
  '{audit: $audit, target: $target, raw_dir: ("raw/" + $audit), results_dir: ("results/" + $audit), target_commit: (if $commit == "" then null else $commit end),
    target_remote: (if $remote == "" then null else $remote end),
    scanned_at: $at, model: (if $model == "" then null else ($model | gsub("[[:cntrl:]]"; " ") | .[0:80]) end),
    tools: $tools, excluded_dirs: $excluded}' > "$RAW/scan_meta.json"
[ -n "${AUDIT_MODEL:-}" ] && info "agent / modèle enregistré : $AUDIT_MODEL"

info "terminé → raw/$AUDIT_NAME/ ($(ls "$RAW" | tr '\n' ' '))"
echo "AUDIT_NAME=$AUDIT_NAME"
