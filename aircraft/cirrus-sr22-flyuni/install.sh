#!/usr/bin/env bash
# Add the FlyUni, PP-CPM and PR-BMD liveries to the Laminar Research Cirrus SR22 that ships with X-Plane 12.
#
# Usage: XPLANE_ROOT=/path/to/X-Plane\ 12 ./install.sh /path/to/flyuni-logo.png [pr-lib|pr-cpd|pp-cpm|pr-bmd|all]
#        XPLANE_ROOT=/path/to/X-Plane\ 12 ./install.sh pp-cpm|pr-bmd
#
#   pr-lib  livery "FlyUni PR-LIB"  satin silver, red window outline
#   pr-cpd  livery "FlyUni PR-CPD"  white, dark belt line and swoosh
#   pp-cpm  livery "PP-CPM"         white and light blue, no FlyUni branding, needs no logo
#   pr-bmd  livery "PR-BMD"         green and silver, no FlyUni branding, needs no logo
#   all     the four (default)
#
# The liveries live in the stock aircraft's liveries folder, so the SR22 keeps its own joystick profile,
# xlua scripts and preferences. Running it again repaints from the stock liveries.
set -euo pipefail

usage() {
  echo "usage: install.sh <flyuni-logo.png> [pr-lib|pr-cpd|pp-cpm|pr-bmd|all]" >&2
  echo "       install.sh pp-cpm|pr-bmd" >&2
  exit 1
}

[[ $# -ge 1 && $# -le 2 ]] || usage
NO_LOGO=""
case "$1" in
  pp-cpm | pr-bmd) [[ $# -eq 1 ]] || usage; NO_LOGO=1; LOGO=""; WHICH="$1" ;;
  pr-lib | pr-cpd | all) echo "$1 needs the FlyUni logo as the first argument" >&2; usage ;;
  *) LOGO="$1"; WHICH="${2:-all}" ;;
esac
case "$WHICH" in
  pr-lib | pr-cpd | pp-cpm | pr-bmd) SCHEMES=("$WHICH") ;;
  all) SCHEMES=(pr-lib pr-cpd pp-cpm pr-bmd) ;;
  *) echo "unknown scheme: $WHICH (pr-lib, pr-cpd, pp-cpm, pr-bmd or all)" >&2; usage ;;
esac

XPLANE_ROOT="${XPLANE_ROOT:-$HOME/Library/Application Support/Steam/steamapps/common/X-Plane 12}"
PYTHON="${PYTHON:-python3}"
BLENDER="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
HERE="$(cd "$(dirname "$0")" && pwd)"
ACF_DIR="$XPLANE_ROOT/Aircraft/Laminar Research/Cirrus SR22"

[[ -d "$ACF_DIR" ]] || { echo "Laminar SR22 not found at $ACF_DIR" >&2; exit 1; }
[[ -n "$NO_LOGO" ]] || [[ -f "$LOGO" ]] || { echo "logo not found: $LOGO" >&2; exit 1; }
"$PYTHON" -c "import PIL, numpy" 2>/dev/null || {
  echo "Python needs Pillow and numpy: $PYTHON -m pip install pillow numpy" >&2
  exit 1
}

CACHE="$(mktemp -d)/sr22-uv-maps.npz"  # the UV maps are rasterized once for all the liveries
trap 'rm -rf "$(dirname "$CACHE")"' EXIT

for scheme in "${SCHEMES[@]}"; do
  case "$scheme" in
    pr-lib) TAIL="PR-LIB"; LIVERY="FlyUni $TAIL"; PAINTER="paint_livery.py" ;;
    pr-cpd) TAIL="PR-CPD"; LIVERY="FlyUni $TAIL"; PAINTER="paint_pr_cpd.py" ;;
    pp-cpm) TAIL="PP-CPM"; LIVERY="$TAIL"; PAINTER="paint_pp_cpm.py" ;;
    pr-bmd) TAIL="PR-BMD"; LIVERY="$TAIL"; PAINTER="paint_pr_bmd.py" ;;
  esac
  DIR="$ACF_DIR/liveries/$LIVERY"
  mkdir -p "$DIR/objects"

  # 1. Paint ext.png and write the normal map and interior texture next to it. Only the FlyUni liveries
  #    take the logo; the icons of the others take metalness and gloss from their own normal map.
  PAINT_ARGS=("$ACF_DIR" --livery "$LIVERY" --cache "$CACHE")
  ICON_ARGS=("$ACF_DIR" --livery "$LIVERY")
  if [[ "$LIVERY" == FlyUni* ]]; then
    PAINT_ARGS+=(--logo "$LOGO")
  else
    ICON_ARGS+=(--materials)
  fi
  "$PYTHON" "$HERE/$PAINTER" "${PAINT_ARGS[@]}"

  # 2. Registration for ATC when this livery is selected.
  printf '%s\n' "$TAIL" > "$DIR/tailnum.txt"

  # 3. Picker icons in the stock style (3/4 view, transparent, reflection) need Blender; without it the
  #    livery shows the aircraft's own icon.
  if [[ -x "$BLENDER" ]] || command -v "$BLENDER" >/dev/null 2>&1; then
    "$BLENDER" -b --factory-startup --python "$HERE/blender_icon.py" -- "${ICON_ARGS[@]}"
  fi
  echo "Done: $DIR"
done
