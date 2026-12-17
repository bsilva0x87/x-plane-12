#!/usr/bin/env bash
# Build a FlyUni Cirrus SR22 from the Laminar Research Cirrus SR22 that ships with X-Plane 12.
#
# Usage: XPLANE_ROOT=/path/to/X-Plane\ 12 ./install.sh /path/to/flyuni-logo.png [pr-lib|pr-cpd]
#
#   pr-lib (default)  "Cirrus SR22 - FlyUni"         satin silver, red window outline
#   pr-cpd            "Cirrus SR22 - FlyUni PR-CPD"  white, dark belt line and swoosh
#
# Quit X-Plane first: it rewrites its preferences on exit.
set -euo pipefail

LOGO="${1:?usage: install.sh <flyuni-logo.png> [pr-lib|pr-cpd]}"
SCHEME="${2:-pr-lib}"
XPLANE_ROOT="${XPLANE_ROOT:-$HOME/Library/Application Support/Steam/steamapps/common/X-Plane 12}"
PYTHON="${PYTHON:-python3}"
HERE="$(cd "$(dirname "$0")" && pwd)"

case "$SCHEME" in
  pr-lib) NAME="Cirrus SR22 - FlyUni";        TAIL="PR-LIB"; PAINTER="paint_livery.py" ;;
  pr-cpd) NAME="Cirrus SR22 - FlyUni PR-CPD"; TAIL="PR-CPD"; PAINTER="paint_pr_cpd.py" ;;
  *) echo "unknown scheme: $SCHEME (pr-lib or pr-cpd)" >&2; exit 1 ;;
esac
SRC="$XPLANE_ROOT/Aircraft/Laminar Research/Cirrus SR22"
DST="$XPLANE_ROOT/Aircraft/$NAME"
MISC="$XPLANE_ROOT/Output/preferences/Miscellaneous.prf"

if pgrep -xq "X-Plane"; then
  echo "Quit X-Plane first." >&2
  exit 1
fi
[[ -d "$SRC" ]] || { echo "Laminar SR22 not found at $SRC" >&2; exit 1; }
[[ -f "$LOGO" ]] || { echo "logo not found: $LOGO" >&2; exit 1; }
"$PYTHON" -c "import PIL, numpy" 2>/dev/null || {
  echo "Python needs Pillow and numpy: $PYTHON -m pip install pillow numpy" >&2
  exit 1
}

# 1. Copy, outside "Laminar Research" so X-Plane updates never touch it.
if [[ ! -d "$DST" ]]; then
  ditto "$SRC" "$DST"
  for f in "Cirrus SR22.acf" "Cirrus SR22_icon11.png" "Cirrus SR22_icon11_thumb.png" \
           "Cirrus SR22_prefs.txt" "Cirrus SR22_vrconfig.txt"; do
    [[ -e "$DST/$f" ]] && mv "$DST/$f" "$DST/${f/Cirrus SR22/$NAME}"
  done
fi
ACF="$DST/$NAME.acf"
PREFS="$DST/${NAME}_prefs.txt"

# 2. Name in the aircraft picker and registration (ATC, tail number).
sed -i '' -e "s/^P acf\/_name .*/P acf\/_name $NAME/" \
          -e "s/^P acf\/_tailnum .*/P acf\/_tailnum $TAIL/" \
          -e "s/^P acf\/_callsign .*/P acf\/_callsign $TAIL/" "$ACF"
if [[ -f "$PREFS" ]]; then
  sed -i '' -e "s/^_livery_req .*/_livery_req 0/" \
            -e "s/^atc\/_acf_tailnumber_ .*/atc\/_acf_tailnumber_ $TAIL/" "$PREFS"
fi

# 3. Use the Cirrus SR22 joystick profile (yoke buttons, pedal curves) for the copy as well.
KEY="P acf_profile ${NAME// /___} Cirrus___SR22"
if [[ -f "$MISC" ]] && ! grep -qF "$KEY" "$MISC"; then
  cp "$MISC" "$MISC.bak"
  printf '%s\n' "$KEY" >> "$MISC"
fi

# 4. Yoke xlua scripts from this repository (the copy already carries any installed on the Laminar SR22).
YOKE="$HERE/../../hardware/logitech-pro-flight-yoke/x-plane/aircraft"
for s in sr22_switch_steps sr22_trim_speed sr22_arrow_hat pilot_eye_up yoke_view_dial; do
  mkdir -p "$DST/plugins/xlua/scripts/$s"
  cp "$YOKE/$s/$s.lua" "$DST/plugins/xlua/scripts/$s/"
done

# 5. Paint and make the picker icons.
"$PYTHON" "$HERE/$PAINTER" "$DST" --logo "$LOGO"
# Picker icons in the stock style (3/4 view, transparent, reflection) need Blender; without it, a flat
# side view is used instead.
BLENDER="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
if [[ -x "$BLENDER" ]] || command -v "$BLENDER" >/dev/null 2>&1; then
  "$BLENDER" -b --factory-startup --python "$HERE/blender_icon.py" -- "$DST"
else
  "$PYTHON" "$HERE/render_preview.py" "$DST" --out "$DST/preview" --icons
fi

echo "Done: $DST"
