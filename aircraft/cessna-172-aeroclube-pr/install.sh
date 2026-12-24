#!/usr/bin/env bash
# Add the Aeroclube do Paraná liveries, and an analog-panel variant without the Garmin 530 and 430, to the Laminar
# Research Cessna 172 SP that ships with X-Plane 12.
#
# Usage: XPLANE_ROOT=/path/to/X-Plane\ 12 ./install.sh [pr-jss|pr-bbe|all]
#
#   pr-jss  livery "Aeroclube PR-JSS"  white, blue and yellow
#   pr-bbe  livery "Aeroclube PR-BBE"  green and white
#   all     both (default)
#
# The liveries live in the stock aircraft's liveries folder and show up in all its variants (steam gauges, analog,
# G1000 and seaplane). Running it again repaints from the stock `full_white` livery and rebuilds the analog variant
# from the stock steam-gauge one.
set -euo pipefail

WHICH="${1:-all}"
XPLANE_ROOT="${XPLANE_ROOT:-$HOME/Library/Application Support/Steam/steamapps/common/X-Plane 12}"
PYTHON="${PYTHON:-python3}"
BLENDER="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
HERE="$(cd "$(dirname "$0")" && pwd)"
ACF_DIR="$XPLANE_ROOT/Aircraft/Laminar Research/Cessna 172 SP"

case "$WHICH" in
  pr-jss | pr-bbe) SCHEMES=("$WHICH") ;;
  all) SCHEMES=(pr-jss pr-bbe) ;;
  *) echo "unknown scheme: $WHICH (pr-jss, pr-bbe or all)" >&2; exit 1 ;;
esac
[[ -d "$ACF_DIR" ]] || { echo "Laminar Cessna 172 SP not found at $ACF_DIR" >&2; exit 1; }
"$PYTHON" -c "import PIL, numpy, scipy" 2>/dev/null || {
  echo "Python needs Pillow, numpy and scipy: $PYTHON -m pip install pillow numpy scipy" >&2
  exit 1
}

# 1. Paint the textures.
"$PYTHON" "$HERE/paint_livery.py" "$ACF_DIR" "${SCHEMES[@]}"

# 2. The analog variant, before the icons because it needs its own.
"$PYTHON" "$HERE/analog_panel.py" "$ACF_DIR"

# 3. Picker icons in the stock style need Blender; without it the liveries show the aircraft's own icon.
if [[ -x "$BLENDER" ]] || command -v "$BLENDER" >/dev/null 2>&1; then
  for scheme in "${SCHEMES[@]}"; do
    LIVERY="Aeroclube $(printf '%s' "$scheme" | tr '[:lower:]' '[:upper:]')"
    "$BLENDER" -b --factory-startup --python "$HERE/blender_render.py" -- "$ACF_DIR" "$LIVERY" --icons
  done
fi
echo "Done: $ACF_DIR"
