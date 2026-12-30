#!/usr/bin/env bash
# Tageslauf der Branchenzeitungen – Schritt 1 (Sammeln) und Schritt 3–5 (Prüfen, Rendern, Sitemap).
# Schritt 2 (drei Modellaufrufe, je Branche einer) liegt dazwischen, siehe zeitung/README.md.
#
#   bash scripts/zeitung/run-daily.sh collect [JJJJ-MM-TT]
#   bash scripts/zeitung/run-daily.sh prompt  [JJJJ-MM-TT]   # gibt die drei fertigen Prompts aus
#   bash scripts/zeitung/run-daily.sh build   [JJJJ-MM-TT]   # validate, render, sitemap, Startseiten
set -euo pipefail
cd "$(dirname "$0")/../.."
STEP="${1:-}"
DATE="${2:-$(date +%F)}"
START="$(python3 -c "import json;print(json.load(open('zeitung/config/branchen.json'))['start'])")"

case "$STEP" in
  collect)
    python3 scripts/zeitung/collect.py --date "$DATE"
    ;;
  prompt)
    python3 scripts/zeitung/make-prompts.py --date "$DATE"
    ;;
  build)
    python3 scripts/zeitung/validate.py --date "$DATE"
    if [[ "$DATE" < "$START" ]]; then
      python3 scripts/zeitung/render.py --date "$DATE" --preview
      echo "Vor dem Start ($START): nur Vorschau in zeitung/_preview, Sitemap unverändert."
    else
      python3 scripts/zeitung/render.py --date "$DATE"
      python3 scripts/zeitung/render.py --sitemap-only
      python3 scripts/build-nodes.py --news-only --lastmod "$DATE"
    fi
    ;;
  *)
    echo "Aufruf: bash scripts/zeitung/run-daily.sh collect|prompt|build [JJJJ-MM-TT]" >&2
    exit 2
    ;;
esac
