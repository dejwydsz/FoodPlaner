#!/bin/sh
# Wszystkie testy Planera na danych przykładowych (python3 + playwright + Chrome). Kod wyjścia 1, gdy coś nie przechodzi.
cd "$(dirname "$0")" || exit 1; bad=0
for t in *.py; do echo "== $t"; w=$(python3 "$t" 2>&1); echo "$w" | grep -E '^(FAIL|BAD|[A-Za-z.]*Error)'; echo "$w" | grep -qE '^FAIL|FAIL$|Error' && bad=1; done
exit $bad
