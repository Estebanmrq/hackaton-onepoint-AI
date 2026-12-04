#!/usr/bin/env bash
# fix.sh : correctifs proposés à partir d'un audit, SANS JAMAIS modifier le code réel du projet.
#
#   scripts/fix.sh prepare  <chemin_du_projet>        copie le projet dans .fixes/<audit>/, un dépôt git jetable :
#                                                      branche « audit » = état audité, branche « fix/<audit> » = correctifs
#   scripts/fix.sh diff     <audit>                   affiche les modifications pas encore commitées de la copie
#   scripts/fix.sh commit   <audit> <ID> "<message>"  un commit par finding, diff exporté, vérification par outil
#   scripts/fix.sh finalize <audit>                   patch global + section « Correctifs proposés » du rapport
#
# Sorties (commitées) : results/<audit>/fixes/{fixes.json, <ID>.diff, all.patch, FIXES.md}
# Variable optionnelle : AUDIT_MODEL="Gemini 3 Pro" (agent / modèle), enregistrée dans fixes.json pour l'interface.
# Copie de travail (ignorée par git) : .fixes/<audit>/
#
# Vérification d'un correctif :
#   - finding Semgrep  → Semgrep relancé sur le fichier corrigé : la règle d'origine ne doit plus sortir ;
#   - finding de dépendance (osv-api, trivy, osv-scanner) → API OSV sur la nouvelle version du package.json ;
#   - finding « llm »  → non vérifié automatiquement (code non exécuté) : à relire.
set -uo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
export PATH="$ROOT/.tools/bin:$ROOT/.venv/bin:$PATH"
GIT_ID=(-c user.name="audit-agent" -c user.email="audit-agent@localhost" -c commit.gpgsign=false)

die()  { echo "erreur : $*" >&2; exit 1; }
have() { command -v "$1" >/dev/null 2>&1; }
abs()  { case "$1" in /*) echo "$1" ;; *) echo "$ROOT/$1" ;; esac; }
# Empreinte de l'état git du vrai projet : si elle change pendant /fix, le code réel a été touché.
project_status() { git -C "$1" status --porcelain --untracked-files=all -- . 2>/dev/null | sha256sum | cut -c1-16; }

load_audit() {
  AUDIT="${1:?audit manquant}"
  [[ "$AUDIT" =~ ^[A-Za-z0-9._-]+$ ]] || die "nom d'audit invalide : $AUDIT"
  WORK="$ROOT/.fixes/$AUDIT"
  META="$ROOT/.fixes/$AUDIT.meta.json"
  RES="$ROOT/results/$AUDIT"
  FIXES="$RES/fixes/fixes.json"
  [ -f "$META" ] && [ -d "$WORK/.git" ] || die "pas de copie de travail pour $AUDIT : lance d'abord scripts/fix.sh prepare <projet>"
  PROJECT_LABEL="$(jq -r .project "$META")"
  PROJECT="$(abs "$PROJECT_LABEL")"
}

guard_real_project() {
  [ "$(project_status "$PROJECT")" = "$(jq -r .baseline "$META")" ] || \
    die "le code réel de $PROJECT_LABEL a été modifié. Les correctifs se font UNIQUEMENT dans .fixes/$AUDIT/ (annule tes modifications dans $PROJECT_LABEL)"
}

# ------------------------------------------------------------------------------- vérification
verify() {
  local finding="$1" source file line rules after still
  source="$(jq -r .source <<<"$finding")"; file="$(jq -r .file <<<"$finding")"; line="$(jq -r '.line // 0' <<<"$finding")"
  V_STATUS="untested"
  V_DETAIL="pas de vérification automatique (source $source, code non exécuté) : correctif à relire"
  case "$source" in
    semgrep)
      [ -f "$ROOT/raw/$AUDIT/semgrep.json" ] || { V_DETAIL="raw/$AUDIT/semgrep.json absent"; return; }
      have semgrep || { V_DETAIL="semgrep absent (scripts/setup.sh)"; return; }
      rules="$(jq -r --arg f "$file" --argjson l "$line" \
        '[.results[] | select(.path == $f and ((.start.line - $l) | fabs) <= 3) | .check_id] | unique | .[]' "$ROOT/raw/$AUDIT/semgrep.json")"
      [ -n "$rules" ] || { V_DETAIL="règle Semgrep d'origine introuvable à $file:$line"; return; }
      if [ ! -f "$WORK/$file" ]; then V_STATUS="verified"; V_DETAIL="$file supprimé par le correctif"; return; fi
      after="$(cd "$WORK" && semgrep scan --config auto --json --quiet "$file" 2>/dev/null | jq -r '[.results[]?.check_id] | unique | .[]')"
      still="$(comm -12 <(sort <<<"$rules") <(sort <<<"$after"))"
      if [ -z "$still" ]; then
        V_STATUS="verified"; V_DETAIL="Semgrep ne signale plus $(paste -sd, <<<"$rules") sur $file"
      else
        V_STATUS="not_fixed"; V_DETAIL="Semgrep signale toujours $(paste -sd, <<<"$still") sur $file"
      fi ;;
    osv-api|trivy|osv-scanner)
      have curl || { V_DETAIL="curl absent"; return; }
      local pj old new name spec version n details=() remaining=0 checked=0
      while IFS= read -r pj; do
        [ -n "$pj" ] || continue
        old="$(git -C "$WORK" show "HEAD~1:$pj" 2>/dev/null | jq -c '.dependencies // {}' 2>/dev/null || echo '{}')"
        new="$(jq -c '.dependencies // {}' "$WORK/$pj" 2>/dev/null || echo '{}')"
        while IFS=$'\t' read -r name spec; do
          [ -n "$name" ] || continue
          version="$(grep -oE '[0-9]+\.[0-9]+\.[0-9]+' <<<"$spec" | head -1)"
          [ -n "$version" ] || continue
          n="$(curl -fsS --max-time 15 -H 'Content-Type: application/json' \
                -d "{\"package\":{\"name\":\"$name\",\"ecosystem\":\"npm\"},\"version\":\"$version\"}" \
                https://api.osv.dev/v1/query 2>/dev/null | jq '[.vulns[]?] | length' 2>/dev/null)"
          [ -n "$n" ] || { details+=("$name@$version : API OSV injoignable"); continue; }
          checked=$((checked + 1)); remaining=$((remaining + n))
          details+=("$name@$version : $n vulnérabilité(s) connue(s)")
        done < <(jq -rn --argjson o "$old" --argjson n "$new" '$n | to_entries[] | select($o[.key] != .value) | "\(.key)\t\(.value)"')
      done < <(git -C "$WORK" show --name-only --format= HEAD | grep -E '(^|/)package\.json$')
      if [ "$checked" -eq 0 ]; then
        V_DETAIL="aucune version de dépendance vérifiable modifiée dans package.json"
      elif [ "$remaining" -eq 0 ]; then
        V_STATUS="verified"; V_DETAIL="API OSV : $(IFS='; '; echo "${details[*]}")"
      else
        V_STATUS="not_fixed"; V_DETAIL="API OSV : $(IFS='; '; echo "${details[*]}")"
      fi ;;
  esac
}

# ------------------------------------------------------------------------------- commandes
cmd="${1:-}"; shift || true
case "$cmd" in
  prepare)
    [ $# -ge 1 ] && [ -d "$1" ] || die "usage : scripts/fix.sh prepare <chemin_du_projet>"
    PROJECT="$(cd "$1" && pwd)"
    case "$PROJECT" in "$ROOT"/*) PROJECT_LABEL="${PROJECT#"$ROOT"/}" ;; *) PROJECT_LABEL="$PROJECT" ;; esac
    AUDIT="$(basename "$PROJECT" | tr -c 'A-Za-z0-9._\n-' '_')"
    RES="$ROOT/results/$AUDIT"
    for f in security a11y green; do
      [ -f "$RES/$f.json" ] || die "pas d'audit pour $AUDIT (results/$AUDIT/$f.json absent) : lance d'abord /audit $PROJECT_LABEL"
    done
    WORK="$ROOT/.fixes/$AUDIT"
    rm -rf "$WORK" "$RES/fixes"
    mkdir -p "$WORK" "$RES/fixes"
    # Copie du projet tel qu'audité (sans .git ni dépendances installées)
    tar -C "$PROJECT" --exclude=.git --exclude=node_modules -cf - . | tar -C "$WORK" -xf -
    git -C "$WORK" init -q -b audit
    git -C "$WORK" add -A
    git "${GIT_ID[@]}" -C "$WORK" commit -q -m "État audité de $PROJECT_LABEL" || die "commit initial impossible"
    git -C "$WORK" checkout -q -b "fix/$AUDIT"
    base="$(git -C "$WORK" rev-parse --short HEAD)"
    jq -n --arg a "$AUDIT" --arg p "$PROJECT_LABEL" --arg b "$base" --arg s "$(project_status "$PROJECT")" \
      '{audit: $a, project: $p, base: $b, baseline: $s}' > "$ROOT/.fixes/$AUDIT.meta.json"
    jq -n --arg a "$AUDIT" --arg p "$PROJECT_LABEL" --arg b "$base" --arg t "$(date -u +%Y-%m-%dT%H:%M:%SZ)" --arg m "${AUDIT_MODEL:-}" \
      '{audit: $a, project: $p, workdir: (".fixes/" + $a), branch: ("fix/" + $a), base_commit: $b, created_at: $t,
        model: (if $m == "" then null else ($m | gsub("[[:cntrl:]]"; " ") | .[0:80]) end), fixes: []}' > "$RES/fixes/fixes.json"
    echo "Copie de travail prête : .fixes/$AUDIT/ (branche fix/$AUDIT). Le code de $PROJECT_LABEL ne sera pas modifié."
    echo "WORKDIR=.fixes/$AUDIT"
    echo "AUDIT_NAME=$AUDIT"
    ;;

  diff)
    load_audit "${1:-}"
    git -C "$WORK" add -A -N . && git -C "$WORK" --no-pager diff --stat && git -C "$WORK" --no-pager diff
    ;;

  commit)
    [ $# -ge 3 ] || die "usage : scripts/fix.sh commit <audit> <ID> \"<message>\""
    load_audit "$1"; ID="$2"; MSG="$3"
    [[ "$ID" =~ ^(SEC|A11Y|GREEN)-[0-9]{3}$ ]] || die "ID de finding invalide : $ID"
    finding="$(jq -c --arg id "$ID" '.findings[]? | select(.id == $id)' "$RES"/security.json "$RES"/a11y.json "$RES"/green.json 2>/dev/null | head -1)"
    [ -n "$finding" ] || die "$ID n'existe pas dans results/$AUDIT/"
    jq -e --arg id "$ID" '.fixes[] | select(.finding_id == $id)' "$FIXES" >/dev/null && die "$ID a déjà un correctif (un commit par finding)"
    guard_real_project
    [ -n "$(git -C "$WORK" status --porcelain)" ] || die "aucune modification dans .fixes/$AUDIT/ : rien à commiter pour $ID"
    git -C "$WORK" add -A
    git "${GIT_ID[@]}" -C "$WORK" commit -q -m "fix($ID): $MSG" || die "commit impossible"
    sha="$(git -C "$WORK" rev-parse --short HEAD)"
    git -C "$WORK" show --format= --patch HEAD > "$RES/fixes/$ID.diff"
    files="$(git -C "$WORK" show --numstat --format= HEAD | jq -R -s \
      '[split("\n")[] | select(length > 0) | split("\t") | {file: .[2], added: (.[0] | tonumber? // 0), removed: (.[1] | tonumber? // 0)}]')"
    verify "$finding"
    jq --argjson f "$finding" --arg id "$ID" --arg msg "$MSG" --arg sha "$sha" --argjson files "$files" \
       --arg vs "$V_STATUS" --arg vd "$V_DETAIL" --arg t "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
      '.fixes += [{finding_id: $id, axe: $f.axe, severity: $f.severity, title: $f.title, source: $f.source,
                   message: $msg, commit: $sha, committed_at: $t, files: $files, diff: ($id + ".diff"),
                   verification: {status: $vs, detail: $vd}}]' "$FIXES" > "$FIXES.tmp" && mv "$FIXES.tmp" "$FIXES"
    label=$(case "$V_STATUS" in verified) echo "vérifié" ;; not_fixed) echo "TOUJOURS SIGNALÉ" ;; *) echo "non vérifié" ;; esac)
    echo "✓ $ID → commit $sha · $label : $V_DETAIL"
    ;;

  finalize)
    load_audit "${1:-}"
    guard_real_project
    if [ -n "$(git -C "$WORK" status --porcelain)" ]; then
      echo "⚠️  modifications non commitées dans .fixes/$AUDIT/ (ignorées) :" >&2
      git -C "$WORK" status --short >&2
    fi
    git -C "$WORK" diff audit "fix/$AUDIT" > "$RES/fixes/all.patch"
    jq --arg t "$(date -u +%Y-%m-%dT%H:%M:%SZ)" '.finalized_at = $t' "$FIXES" > "$FIXES.tmp" && mv "$FIXES.tmp" "$FIXES"
    PY="$ROOT/.venv/bin/python"; [ -x "$PY" ] || PY=python3
    "$PY" "$ROOT/scripts/report.py" "$AUDIT" >/dev/null || die "génération du rapport impossible"
    jq -r '"\(.fixes | length) correctif(s) : \([.fixes[] | select(.verification.status == "verified")] | length) vérifié(s), \([.fixes[] | select(.verification.status == "not_fixed")] | length) toujours signalé(s), \([.fixes[] | select(.verification.status == "untested")] | length) non vérifié(s)"' "$FIXES"
    echo "→ results/$AUDIT/fixes/ (FIXES.md, all.patch, un .diff par finding) ; section « Correctifs proposés » dans results/$AUDIT/REPORT.md"
    ;;

  *)
    sed -n '2,10p' "$0" | sed 's/^# \{0,1\}//'
    exit 2 ;;
esac
