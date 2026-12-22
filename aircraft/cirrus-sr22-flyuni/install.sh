#!/usr/bin/env bash
# Add the FlyUni liveries to the Laminar Research Cirrus SR22 that ships with X-Plane 12.
#
# Usage: XPLANE_ROOT=/path/to/X-Plane\ 12 ./install.sh /path/to/flyuni-logo.png [pr-lib|pr-cpd|all]
#
#   pr-lib  livery "FlyUni PR-LIB"  satin silver, red window outline
#   pr-cpd  livery "FlyUni PR-CPD"  white, dark belt line and swoosh
#   all     both (default)
#
# The liveries live in the stock aircraft's liveries folder, so the SR22 keeps its own joystick profile,
# xlua scripts and preferences. Running it again repaints from the stock liveries.
set -euo pipefail

LOGO="${1:?usage: install.sh <flyuni-logo.png> [pr-lib|pr-cpd|all]}"
WHICH="${2:-all}"
XPLANE_ROOT="${XPLANE_ROOT:-$HOME/Library/Application Support/Steam/steamapps/common/X-Plane 12}"
PYTHON="${PYTHON:-python3}"
BLENDER="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
HERE="$(cd "$(dirname "$0")" && pwd)"
ACF_DIR="$XPLANE_ROOT/Aircraft/Laminar Research/Cirrus SR22"

[[ -d "$ACF_DIR" ]] || { echo "Laminar SR22 not found at $ACF_DIR" >&2; exit 1; }
[[ -f "$LOGO" ]] || { echo "logo not found: $LOGO" >&2; exit 1; }
"$PYTHON" -c "import PIL, numpy" 2>/dev/null || {
  echo "Python needs Pillow and numpy: $PYTHON -m pip install pillow numpy" >&2
  exit 1
}
case "$WHICH" in
  pr-lib) SCHEMES=(pr-lib) ;;
  pr-cpd) SCHEMES=(pr-cpd) ;;
  all) SCHEMES=(pr-lib pr-cpd) ;;
  *) echo "unknown scheme: $WHICH (pr-lib, pr-cpd or all)" >&2; exit 1 ;;
esac

CACHE="$(mktemp -d)/sr22-uv-maps.npz"  # the UV maps are rasterized once for both liveries
trap 'rm -rf "$(dirname "$CACHE")"' EXIT

for scheme in "${SCHEMES[@]}"; do
  case "$scheme" in
    pr-lib) TAIL="PR-LIB"; PAINTER="paint_livery.py" ;;
    pr-cpd) TAIL="PR-CPD"; PAINTER="paint_pr_cpd.py" ;;
  esac
  LIVERY="FlyUni $TAIL"
  DIR="$ACF_DIR/liveries/$LIVERY"
  mkdir -p "$DIR/objects"

  # 1. Paint ext.png (and copy the base livery's normal map and interior texture).
  "$PYTHON" "$HERE/$PAINTER" "$ACF_DIR" --logo "$LOGO" --livery "$LIVERY" --cache "$CACHE"

  # 2. Registration for ATC when this livery is selected.
  printf '%s\n' "$TAIL" > "$DIR/tailnum.txt"

  # 3. Picker icons in the stock style (3/4 view, transparent, reflection) need Blender; without it the
  #    livery shows the aircraft's own icon.
  if [[ -x "$BLENDER" ]] || command -v "$BLENDER" >/dev/null 2>&1; then
    "$BLENDER" -b --factory-startup --python "$HERE/blender_icon.py" -- "$ACF_DIR" --livery "$LIVERY"
  fi
  echo "Done: $DIR"
done
