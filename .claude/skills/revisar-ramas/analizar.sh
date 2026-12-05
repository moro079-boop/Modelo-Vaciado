#!/usr/bin/env bash
# Solo lectura. Uso: analizar.sh /ruta/al/repo
set -u
repo=${1:?ruta del repositorio}
cd "$repo" || exit 1
url=$(git remote get-url origin)
slug=$(printf '%s' "$url" | sed -E 's#\.git$##; s#.*/([^/]+/[^/]+)$#\1#')
git fetch -q --all --prune 2>/dev/null
actual=$(git branch --show-current)
echo "## $slug  (rama actual: $actual)"
printf '%-52s %6s %6s %-10s %-26s %s\n' RAMA ADEL ATRAS FECHA PR ULTIMO_COMMIT
git for-each-ref --format='%(refname:short)' refs/remotes/origin | grep -v -E '^origin$|/HEAD$' | sed 's#^origin/##' | while read -r b; do
  [ "$b" = main ] && continue
  read -r atras adel < <(git rev-list --left-right --count "origin/main...origin/$b")
  fecha=$(git log -1 --format=%cs "origin/$b")
  asunto=$(git log -1 --format=%s "origin/$b" | cut -c1-70)
  pr=$(gh api -X GET "repos/$slug/pulls" -f head="${slug%%/*}:$b" -f state=all --jq 'if length==0 then "sin PR" else .[0] | "#\(.number) \(.state)\(if .merged_at then " fusionado" else "" end)" end' 2>/dev/null || echo "PR?")
  cont=""; git merge-base --is-ancestor "origin/$b" origin/main 2>/dev/null && cont=" [en main]"
  [ "$b" = "$actual" ] && cont="$cont [SESION ACTUAL]"
  printf '%-52s %6s %6s %-10s %-26s %s%s\n' "$b" "$adel" "$atras" "$fecha" "$pr" "$asunto" "$cont"
done
