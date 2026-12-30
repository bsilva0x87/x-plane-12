#!/usr/bin/env bash
# Build opentrack (with its webcam face tracker) and the X-Plane Head Tracking plugin on macOS, and install both.
# Close X-Plane and opentrack first.
#
# Usage: XPLANE_ROOT=/path/to/X-Plane\ 12 ./build.sh [app] [plugin]     (default: both)
#
# Needs the Xcode command line tools, Homebrew and about 2 GB free in $WORK while it builds:
#   brew install cmake ninja qtbase qttools onnxruntime libomp
# Sources are pinned below and downloaded to $WORK, which can be deleted afterwards.
set -euo pipefail

OPENTRACK_REPO=https://github.com/matatata/opentrack.git   # the macOS fork of opentrack
OPENTRACK_COMMIT=ecd9f6412d1cd1479508f6ec873fd11300b56c47  # 2026.1.1-matatata.4 plus two build fixes
OPENCV_TAG=4.12.0
XPSDK_URL=https://developer.x-plane.com/wp-content/plugins/code-sample-generation/sdk_zip_files/XPSDK430.zip

XPLANE_ROOT="${XPLANE_ROOT:-$HOME/Library/Application Support/Steam/steamapps/common/X-Plane 12}"
WORK="${WORK:-${TMPDIR:-/tmp}/head-tracking-build}"
APPS="${APPS:-/Applications}"
HERE="$(cd "$(dirname "$0")" && pwd)"
PLUGINS="$XPLANE_ROOT/Resources/plugins"
PROFILES="$HOME/Library/Application Support/opentrack-2.3"

build_app() {
  local brew omp ninja_jobs
  brew="$(brew --prefix)"
  omp="$brew/opt/libomp"
  ninja_jobs="${JOBS:-$(( $(sysctl -n hw.ncpu) * 2 / 3 ))}"

  if [[ ! -d "$WORK/opencv" ]]; then
    git clone -q --depth 1 -b "$OPENCV_TAG" https://github.com/opencv/opencv.git "$WORK/opencv"
    git -C "$WORK/opencv" apply "$HERE/patches/opencv.patch"
  fi
  if [[ ! -d "$WORK/opentrack" ]]; then
    git clone -q "$OPENTRACK_REPO" "$WORK/opentrack"
    git -C "$WORK/opentrack" checkout -q "$OPENTRACK_COMMIT"
    git -C "$WORK/opentrack" apply "$HERE/patches/opentrack.patch"
  fi

  # Only the OpenCV modules that the tracker needs, linked into the app. Homebrew's build brings far more.
  cmake -S "$WORK/opencv" -B "$WORK/build-opencv" -G Ninja -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_INSTALL_PREFIX="$WORK/opencv-install" -DBUILD_LIST=core,imgproc,imgcodecs,calib3d,videoio \
    -DBUILD_SHARED_LIBS=OFF -DBUILD_TESTS=OFF -DBUILD_PERF_TESTS=OFF -DBUILD_EXAMPLES=OFF -DBUILD_opencv_apps=OFF \
    -DBUILD_JAVA=OFF -DBUILD_opencv_python3=OFF -DBUILD_ZLIB=ON -DBUILD_PNG=ON -DBUILD_JPEG=ON \
    -DWITH_{ADE,AVIF,EIGEN,FFMPEG,GSTREAMER,ITT,JASPER,LAPACK,OPENCL,OPENEXR,OPENJPEG,PROTOBUF,TIFF,WEBP}=OFF
  nice ninja -C "$WORK/build-opencv" -j "$ninja_jobs" install

  local omp_flags="-Xpreprocessor -fopenmp -I$omp/include"
  cmake -S "$WORK/opentrack" -B "$WORK/build-opentrack" -G Ninja -DCMAKE_BUILD_TYPE=Release \
    -DCMAKE_OSX_ARCHITECTURES="$(uname -m)" -DCMAKE_INSTALL_PREFIX="$WORK/install" \
    -DOpenCV_DIR="$WORK/opencv-install/lib/cmake/opencv4" -DONNXRuntime_DIR="$brew/opt/onnxruntime" \
    -DOpenMP_C_FLAGS="$omp_flags" -DOpenMP_C_LIB_NAMES=omp -DOpenMP_CXX_FLAGS="$omp_flags" \
    -DOpenMP_CXX_LIB_NAMES=omp -DOpenMP_omp_LIBRARY="$omp/lib/libomp.dylib"
  # The install step ends in upstream's own bundling script; the steps below replace it.
  nice ninja -C "$WORK/build-opentrack" -j "$ninja_jobs"
  rm -rf "$WORK/install"
  cmake --install "$WORK/build-opentrack" > "$WORK/install.log" 2>&1 || true

  local app="$WORK/install/opentrack.app" icons="$WORK/opentrack.iconset" size
  [[ -f "$app/Contents/PlugIns/opentrack/opentrack-tracker-neuralnet.dylib" ]] ||
    { echo "The face tracker was not built; see $WORK/install.log" >&2; exit 1; }

  mkdir -p "$icons"
  for size in 16 32 128 256 512; do
    sips -z $size $size "$WORK/opentrack/gui/images/opentrack.png" --out "$icons/icon_${size}x${size}.png" > /dev/null
  done
  iconutil -c icns -o "$app/Contents/Resources/opentrack.icns" "$icons"

  # Copy Qt, ONNX Runtime and OpenMP into the app, so a Homebrew upgrade cannot break it. Then sign it locally:
  # macOS ties the camera permission to the signature, so every new build asks for it again.
  macdeployqt "$app" -verbose=1
  codesign --force --deep --sign - "$app"
  codesign --verify --deep --strict "$app"

  rm -rf "$APPS/opentrack.app"
  ditto "$app" "$APPS/opentrack.app"
  # macOS slows down apps with a covered window, and X-Plane in full screen covers this one.
  defaults write com.github.opentrack NSAppSleepDisabled -bool YES
  # Start tracking as soon as opentrack opens with X-Plane running; the plugin opens it only when it is turned on. Leave a list that is already there alone.
  if [[ -z "$(defaults read com.opentrack-2-3 executable-list 2>/dev/null)" ]]; then
    defaults write com.opentrack-2-3 executable-list -string $'\x1eX-Plane\x1fX-Plane Head Tracking.ini'
    defaults write com.opentrack-2-3 executable-detector-enabled -bool YES
  fi
  mkdir -p "$PROFILES"
  # Keep a profile that is already there: opentrack saves changes to it.
  cp -n "$HERE/X-Plane Head Tracking.ini" "$PROFILES/" || true
  echo "Installed: $APPS/opentrack.app"
}

build_plugin() {
  [[ -d "$PLUGINS/XPLM.framework" ]] || { echo "X-Plane 12 not found at $XPLANE_ROOT" >&2; exit 1; }
  if [[ ! -d "$WORK/SDK" ]]; then
    curl -fsSL -o "$WORK/xpsdk.zip" "$XPSDK_URL"
    unzip -q "$WORK/xpsdk.zip" -d "$WORK"
  fi
  local out="$PLUGINS/HeadTracking/mac_x64"
  mkdir -p "$out"
  "${CC:-clang}" -bundle -std=c11 -O2 -Wall -Wextra -fvisibility=hidden -DAPL=1 -DIBM=0 -DLIN=0 \
    -arch arm64 -arch x86_64 -mmacosx-version-min=12.0 -I"$WORK/SDK/CHeaders/XPLM" \
    -F"$PLUGINS" -framework XPLM -framework ApplicationServices -framework OpenGL "$HERE/head_tracking.c" -o "$out/HeadTracking.xpl"
  # Keep curves that are already there: the pilot may have tuned them.
  cp -n "$HERE/curves.txt" "$PLUGINS/HeadTracking/" || true
  echo "Installed: $out/HeadTracking.xpl"
}

mkdir -p "$WORK"
for target in "${@:-app plugin}"; do
  for part in $target; do
    case "$part" in
      app) build_app ;;
      plugin) build_plugin ;;
      *) echo "Unknown target: $part" >&2; exit 2 ;;
    esac
  done
done
