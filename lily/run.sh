# LilyPond source -> event rows. Source this file, then: run NAME SOURCE_FOLDER MAIN_FILE.ly   (writes events/NAME.txt; needs LilyPond 2.24)
PODIUM=$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)
run(){ ( set -e; mkdir -p "$PODIUM/build/ly/$1"; cp -r "$2"/. "$PODIUM/build/ly/$1/"; cd "$PODIUM/build/ly/$1"
  find . -name '*ly' -exec convert-ly -e -c {} \; >/dev/null 2>&1 || true
  EVOUT="$PODIUM/events/$1.txt" timeout 200 lilypond -dno-print-pages -dno-point-and-click -dinclude-settings="$PODIUM/lily/dump.ily" "$3" >"$PODIUM/build/ly/$1.log" 2>&1 || true
  echo "$1 $(wc -l <"$PODIUM/events/$1.txt") rows, $(grep -c error "$PODIUM/build/ly/$1.log") errors" ); }
