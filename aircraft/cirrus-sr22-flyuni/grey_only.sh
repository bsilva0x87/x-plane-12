#!/usr/bin/env bash
# Keep one stock paint on the Laminar Research Cirrus SR22: the all-grey "Rhodium Sterling".
#
# Usage: XPLANE_ROOT=/path/to/X-Plane\ 12 ./grey_only.sh [--restore]
#
#   (no argument)  copy Rhodium Sterling over the default paint and move the five stock liveries to the reserve
#   --restore      put the default paint and the five stock liveries back
#
# The reserve is SR22_RESERVE (default "$HOME/X-Plane 12 Reserva/Cirrus SR22"). Other liveries are never
# touched. Running it again changes nothing; run it again after an X-Plane update brings the stock paints back.
set -euo pipefail

usage="usage: grey_only.sh [--restore]"
[[ $# -le 1 ]] || { echo "$usage" >&2; exit 1; }
MODE="${1:-grey}"
case "$MODE" in
  grey | --restore) ;;
  *) echo "$usage" >&2; exit 1 ;;
esac

XPLANE_ROOT="${XPLANE_ROOT:-$HOME/Library/Application Support/Steam/steamapps/common/X-Plane 12}"
RESERVE="${SR22_RESERVE:-$HOME/X-Plane 12 Reserva/Cirrus SR22}"
ACF_DIR="$XPLANE_ROOT/Aircraft/Laminar Research/Cirrus SR22"
GREY="Rhodium Sterling"
STOCK=("Carbon CorsoWhite" "Carbon FrostWhite" "Carbon ZanzibarWhite" "Platinum BajaWhite" "$GREY")
PAINT=("Cirrus SR22_icon11.png" "Cirrus SR22_icon11_thumb.png" "objects/ext.png" "objects/ext_NML.png" "objects/int1.png")

[[ -d "$ACF_DIR" ]] || { echo "Laminar SR22 not found at $ACF_DIR" >&2; exit 1; }
if pgrep -x 'X-Plane|X-Plane-x86_64' >/dev/null 2>&1; then
  echo "X-Plane is running: quit it first" >&2
  exit 1
fi

CHANGED=0

same() { [[ -f "$1" && -f "$2" ]] && cmp -s "$1" "$2"; }

# Copy $1 to $2 through a temporary file, so $2 is replaced only by a verified copy.
put_file() {
  mkdir -p "$(dirname "$2")"
  cp -p "$1" "$2.new"
  cmp "$1" "$2.new" || { echo "copy failed: $2" >&2; exit 1; }
  mv -f "$2.new" "$2"
  CHANGED=1
}

# True if default paint file $1 is the grey paint, as shipped now or as kept in the reserve.
is_grey() {
  same "$ACF_DIR/$1" "$ACF_DIR/liveries/$GREY/$1" || same "$ACF_DIR/$1" "$RESERVE/liveries/$GREY/$1"
}

grey_only() {
  local f src livery dir
  # Check every source before changing anything.
  for f in "${PAINT[@]}"; do
    [[ -f "$ACF_DIR/liveries/$GREY/$f" || -f "$RESERVE/liveries/$GREY/$f" ]] || {
      echo "$GREY file '$f' not found in $ACF_DIR/liveries or $RESERVE/liveries" >&2
      exit 1
    }
  done

  # 1. Default paint. A file that is not grey is kept in the reserve before it is overwritten.
  for f in "${PAINT[@]}"; do
    src="$ACF_DIR/liveries/$GREY/$f"
    [[ -f "$src" ]] || src="$RESERVE/liveries/$GREY/$f"
    same "$src" "$ACF_DIR/$f" && continue
    if [[ -f "$ACF_DIR/$f" ]] && ! is_grey "$f" && ! same "$ACF_DIR/$f" "$RESERVE/default/$f"; then
      put_file "$ACF_DIR/$f" "$RESERVE/default/$f"
    fi
    put_file "$src" "$ACF_DIR/$f"
    echo "default paint: $f"
  done

  # 2. Stock liveries. Each file replaces its reserve copy; the source goes only after all are verified.
  for livery in "${STOCK[@]}"; do
    dir="$ACF_DIR/liveries/$livery"
    [[ -d "$dir" ]] || continue
    while IFS= read -r -d '' f; do
      f="${f#"$dir"/}"
      same "$dir/$f" "$RESERVE/liveries/$livery/$f" || put_file "$dir/$f" "$RESERVE/liveries/$livery/$f"
    done < <(find "$dir" -type f -print0)
    rm -rf "$dir"
    CHANGED=1
    echo "moved to reserve: $livery"
  done
}

restore() {
  local f livery dir kept differs
  # 1. Default paint, first: the grey livery is still where is_grey looks for it. A file that is not
  #    grey (for example a newer stock paint from an update) is left alone.
  for f in "${PAINT[@]}"; do
    if [[ ! -f "$RESERVE/default/$f" ]]; then
      if is_grey "$f"; then echo "warning: no default copy of '$f' in the reserve, left grey" >&2; fi
      continue
    fi
    same "$RESERVE/default/$f" "$ACF_DIR/$f" && continue
    if [[ ! -f "$ACF_DIR/$f" ]] || is_grey "$f"; then
      put_file "$RESERVE/default/$f" "$ACF_DIR/$f"
      echo "default paint restored: $f"
    fi
  done

  # 2. Stock liveries. Files already in the aircraft win; a reserve copy that differs from them is kept.
  for livery in "${STOCK[@]}"; do
    kept="$RESERVE/liveries/$livery"
    dir="$ACF_DIR/liveries/$livery"
    [[ -d "$kept" ]] || continue
    differs=0
    while IFS= read -r -d '' f; do
      f="${f#"$kept"/}"
      [[ -f "$dir/$f" ]] || put_file "$kept/$f" "$dir/$f"
      same "$kept/$f" "$dir/$f" || differs=1
    done < <(find "$kept" -type f -print0)
    if [[ $differs -eq 0 ]]; then
      rm -rf "$kept"
      CHANGED=1
      echo "restored: $livery"
    else
      echo "kept the aircraft's own $livery; the older copy stays in $kept"
    fi
  done
}

if [[ "$MODE" == --restore ]]; then restore; else grey_only; fi
[[ $CHANGED -eq 1 ]] || echo "nothing to do"
