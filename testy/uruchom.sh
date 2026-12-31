#!/bin/sh
# Wszystkie testy Planera na danych przykładowych (python3 + playwright + Chrome), po trzy naraz. Kod wyjścia 1, gdy coś nie przechodzi.
cd "$(dirname "$0")" || exit 1; d=$(mktemp -d)
ls -S *.py | xargs -P 3 -I{} sh -c 'python3 "$1" > "$2/$1.txt" 2>&1; echo $? > "$2/$1.kod"' _ {} "$d"
bad=0; for t in *.py; do echo "== $t"; grep -E '^(FAIL|BAD|[A-Za-z._]*Error)' "$d/$t.txt"; grep -qE '^FAIL|FAIL$|Error' "$d/$t.txt" && bad=1; [ "$(cat "$d/$t.kod")" = 0 ] || { echo "kod wyjścia $(cat "$d/$t.kod")"; bad=1; }; done
echo "== pobieranie_strony.mjs"; node pobieranie_strony.mjs 2>&1 | grep -E '^(FAIL|BAD|[A-Za-z._]*Error)' > "$d/n"; cat "$d/n"; grep -q '^BAD 0$' "$d/n" || bad=1
rm -rf "$d"; exit $bad
