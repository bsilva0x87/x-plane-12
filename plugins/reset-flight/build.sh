#!/usr/bin/env bash
# Build the Reset Flight plugin on macOS and install it into X-Plane 12. Close X-Plane first.
#
# Usage: XPLANE_ROOT=/path/to/X-Plane\ 12 ./build.sh
#
# Needs the Xcode command line tools (xcode-select --install). It links against the XPLM framework
# that ships with X-Plane, so the X-Plane SDK is not needed.
set -euo pipefail

XPLANE_ROOT="${XPLANE_ROOT:-$HOME/Library/Application Support/Steam/steamapps/common/X-Plane 12}"
CC="${CC:-clang}"
HERE="$(cd "$(dirname "$0")" && pwd)"
PLUGINS="$XPLANE_ROOT/Resources/plugins"
OUT="$PLUGINS/ResetFlight/mac_x64"

[[ -d "$PLUGINS/XPLM.framework" ]] || { echo "X-Plane 12 not found at $XPLANE_ROOT" >&2; exit 1; }

mkdir -p "$OUT"
"$CC" -bundle -std=c11 -O2 -Wall -Wextra -fvisibility=hidden \
  -arch arm64 -arch x86_64 -mmacosx-version-min=12.0 \
  -F"$PLUGINS" -framework XPLM \
  "$HERE/reset_flight.c" -o "$OUT/ResetFlight.xpl"
echo "Installed: $OUT/ResetFlight.xpl"
