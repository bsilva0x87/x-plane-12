#!/usr/bin/env bash
# Build the Cessna 152 of the Aeroclube do Paraná, an aircraft of its own with the club's liveries and an analog panel, from the Laminar Research Cessna 172 SP and Piper PA-18 that ship with X-Plane 12.
#
# Usage: XPLANE_ROOT=/path/to/X-Plane\ 12 ./install.sh
#
# LIVERIES below is the list of liveries (C152_LIVERIES overrides it): keys of schemes.py in this folder, or pr-jss and
# pr-bbe of the Cessna 172 folder. The first one gives the default tail number.
#
# The aircraft goes to "$XPLANE_ROOT/Aircraft/Cessna 152 Aeroclube" (C152_DIR overrides it). Every run starts again
# from a copy of the stock 172 and replaces the folder of the previous build; only the settings X-Plane saved for the
# aircraft (Cessna_152_prefs.txt) are kept. The stock aircraft are only read.
set -euo pipefail

read -r -a LIVERIES <<<"${C152_LIVERIES:-pp-phm pr-acp}"         # or: pr-jss pr-bbe

XPLANE_ROOT="${XPLANE_ROOT:-$HOME/Library/Application Support/Steam/steamapps/common/X-Plane 12}"
PYTHON="${PYTHON:-python3}"
BLENDER="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
HERE="$(cd "$(dirname "$0")" && pwd)"
SHARED="$HERE/../cessna-172-aeroclube-pr"       # painting and rendering scripts
YOKE="$HERE/../../hardware/logitech-pro-flight-yoke/x-plane/aircraft"   # scripts of the yoke profile
STOCK="$XPLANE_ROOT/Aircraft/Laminar Research/Cessna 172 SP"
PIPER="$XPLANE_ROOT/Aircraft/Laminar Research/Piper PA-18 Super Cub"
DEST="${C152_DIR:-$XPLANE_ROOT/Aircraft/Cessna 152 Aeroclube}"
DEST="${DEST%/}"
MARKER=".cessna-152-aeroclube-pr"               # says that this script made the folder and may replace it
export PYTHONDONTWRITEBYTECODE=1

[[ -f "$STOCK/Cessna_172SP.acf" ]] || { echo "Laminar Cessna 172 SP not found at $STOCK" >&2; exit 1; }
[[ -f "$PIPER/PA-18-150_cockpit.obj" ]] || { echo "Laminar Piper PA-18 not found at $PIPER" >&2; exit 1; }
"$PYTHON" -c "import PIL, numpy, scipy" 2>/dev/null || {
  echo "Python needs Pillow, numpy and scipy: $PYTHON -m pip install pillow numpy scipy" >&2
  exit 1
}
if [[ -e "$DEST" || -L "$DEST" ]] && [[ -L "$DEST" || ! -f "$DEST/$MARKER" ]]; then
  echo "Not replacing $DEST: this script did not create it (no $MARKER file). Move it away or set C152_DIR." >&2
  exit 1
fi

# 1. Copy the stock aircraft to a working folder; on APFS the files are clones that take no extra space.
mkdir -p "$(dirname "$DEST")"
STAGE="$(mktemp -d "$(dirname "$DEST")/.cessna-152-build.XXXXXX")"
trap 'rm -rf "$STAGE"' EXIT
cp -cRL "$STOCK/." "$STAGE/" 2>/dev/null || cp -RL "$STOCK/." "$STAGE/"
chmod 755 "$STAGE"

# 2. Keep only what the steam-gauge variant and the paint need: no other variants, manuals, liveries or earlier builds.
for file in "$STAGE"/*; do
  case "${file##*/}" in
    cockpit_3d | fmod | liveries | objects | plugins) ;;
    Cessna_172SP.acf | Cessna_172SP_cockpit.obj | Cessna_172SP_vrconfig.txt | Cessna_172SP_prefs.txt) ;;
    Cessna_172SP_prop_disc_2.png | Cessna_172SP_icon11.png | Cessna_172SP_icon11_thumb.png) ;;
    *) rm -rf "$file" ;;
  esac
done
find "$STAGE/fmod" -name '*.snd' ! -name Cessna_172SP.snd -delete
find "$STAGE/liveries" -mindepth 1 -maxdepth 1 ! -name full_white -exec rm -rf {} +
rm -rf "$STAGE/objects/cockpit_panel_analog"* "$STAGE/objects/glass_inn_analog.obj" \
  "$STAGE/objects/instruments/analog_panel"

# The commands the "Cessna 152" joystick profile binds, and the view and parking brake scripts of this cockpit, from the
# yoke setup; the Cessna 172 ones that the copy may carry, which nothing here uses, go away.
rm -rf "$STAGE/plugins/xlua/scripts/c172_switch_steps" "$STAGE/plugins/xlua/scripts/c172_trim_speed"
for script in c152_switch_steps c152_trim_speed ignition_key yoke_view_dial c172_park_brake c172_default_view cockpit_defaults; do
  mkdir -p "$STAGE/plugins/xlua/scripts/$script"
  cp "$YOKE/$script/$script.lua" "$STAGE/plugins/xlua/scripts/$script/"
done

# 3. Paint the liveries from the stock white one, which then goes away.
SCHEMES_FILE=()
if [[ -f "$HERE/schemes.py" ]]; then SCHEMES_FILE=(--schemes-file "$HERE/schemes.py"); fi
"$PYTHON" "$SHARED/paint_livery.py" "$STAGE" "${LIVERIES[@]}" --badge "CESSNA 152" ${SCHEMES_FILE[@]+"${SCHEMES_FILE[@]}"}
rm -rf "$STAGE/liveries/full_white"

# 4. The panel and the Cessna_152 files; then drop the 172 files they were derived from.
TAIL="$(printf '%s' "${LIVERIES[0]}" | tr '[:lower:]' '[:upper:]')"
"$PYTHON" "$HERE/analog_panel.py" "$STAGE" "$PIPER" "$TAIL"
if [[ -f "$HERE/cockpit.py" ]]; then "$PYTHON" "$HERE/cockpit.py" "$STAGE" "$PIPER" "${LIVERIES[@]}"; fi
rm -f "$STAGE/Cessna_172SP"* "$STAGE/fmod/Cessna_172SP.snd"

# 5. Picker icons in the stock style need Blender; without it the liveries show the aircraft's own icon.
if [[ -x "$BLENDER" ]] || command -v "$BLENDER" >/dev/null 2>&1; then
  for livery in "$STAGE/liveries"/*/; do
    "$BLENDER" -b --factory-startup --python "$SHARED/blender_render.py" -- "$STAGE" "$(basename "$livery")" --icons
  done
fi

# 6. The default paint and icons are those of the first livery: the stock ones carry another registration.
FIRST="$STAGE/liveries/Aeroclube $TAIL"
[[ -d "$FIRST/objects" ]] || { echo "No paint of the first livery at $FIRST" >&2; exit 1; }
for file in "$FIRST/objects"/*; do
  name="${file##*/}"
  rm -f "$STAGE/objects/${name%.*}.dds" "$STAGE/objects/${name%.*}.png"     # X-Plane would read the .dds first
  cp "$file" "$STAGE/objects/$name"
done
for icon in "$FIRST"/*_icon11*.png; do                                      # none without Blender
  if [[ -f "$icon" ]]; then cp "$icon" "$STAGE/"; fi
done

# 7. Flight model, then put the new build in the place of the previous one.
if [[ -f "$DEST/Cessna_152_prefs.txt" && -f "$DEST/Cessna_152.acf" ]]; then
  # a tail number still at the default of the previous build follows the list of liveries
  OLD_TAIL="$(sed -n 's|^P acf/_tailnum ||p' "$DEST/Cessna_152.acf")"
  sed "s|^atc/_acf_tailnumber_ $OLD_TAIL\$|atc/_acf_tailnumber_ $TAIL|" "$DEST/Cessna_152_prefs.txt" \
    > "$STAGE/Cessna_152_prefs.txt"
fi
"$PYTHON" "$HERE/flight_model.py" "$STAGE/Cessna_152.acf"
touch "$STAGE/$MARKER"
rm -rf "$DEST"
mv "$STAGE" "$DEST"
trap - EXIT
echo "Done: $DEST"
