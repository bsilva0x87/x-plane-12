# X-Plane Head Tracking

Look around the 3-D cockpit by moving your head, with a webcam and no other hardware. Two parts, both running natively
on Apple Silicon:

| Part | What it does |
|---|---|
| [opentrack](https://github.com/matatata/opentrack) (macOS fork) | Reads the webcam, finds the face with a neural network and publishes the head pose |
| `head_tracking.c`, a small X-Plane plugin | Adds that pose to the pilot's view |

The video stays on the computer: opentrack sends out only the six numbers of the pose, through shared memory.

## Why not opentrack's own X-Plane plugin

It writes the head position and angles on every frame, so while it runs the `W` key, the view hat, the yoke mode dial
(`yoke_view_dial.lua`) and the default view scripts (`c172_default_view.lua` and the like) have no effect. The plugin
here keeps the view those controls set and adds the pose on top of it:

- `W`, the dial, the hat and the arrow keys keep working, and the head moves around wherever they leave the view.
- While the hat is held or the right mouse button is down, head rotation pauses, then carries on from the new view.
- Tracking is off until you turn it on, and the view glides back when opentrack stops or loses the face.
- It acts only in the 3-D cockpit view.

## Install

Close X-Plane and opentrack, then:

```bash
brew install cmake ninja qtbase qttools onnxruntime libomp
XPLANE_ROOT="/path/to/X-Plane 12" plugins/head-tracking/build.sh
```

The script downloads pinned sources and installs `/Applications/opentrack.app`, the profile `X-Plane Head Tracking.ini` in
`~/Library/Application Support/opentrack-2.3/` and `Resources/plugins/HeadTracking/mac_x64/HeadTracking.xpl`.
`build.sh app` or `build.sh plugin` builds only one part.

The author of the fork also offers a signed and notarized opentrack at
[matatata.gumroad.com](https://matatata.gumroad.com/l/macopentrack) (pay what you want). It works with this plugin and
profile, but without the patches below.

| Patch | Why |
|---|---|
| `patches/opencv.patch` | OpenCV asks the camera session for a size but leaves the device format alone, so 60 fps may not be on offer. The patch picks the format with the requested size and the highest frame rate. |
| `patches/opentrack.patch` | Keeps profiles out of the Documents folder, which needs its own privacy permission, and fixes the build with Homebrew |

## Use

Once, before the first flight: open opentrack, pick the profile **X-Plane Head Tracking** and press **Start**. macOS asks
for the camera: choose **Allow**, then quit opentrack.

1. X-Plane always starts with the tracking and the camera off, in every aircraft. Choose **Plugins → X-Plane Head
   Tracking → Enabled**: the plugin opens opentrack behind X-Plane, and opentrack turns the camera on and starts tracking.
2. A notice asks you to look straight ahead. Sit as you fly and hold still for 2 seconds: that pose becomes the neutral
   one and the view starts to follow. It appears again each time the tracking is turned on. Press **W** to center at any
   time. The notice is in Portuguese when that is one of the preferred languages in macOS, and in English otherwise.
3. Choose **Enabled** again to turn the tracking off. That closes opentrack, so the camera goes off too. Closing X-Plane
   with the tracking on does the same.

X-Plane also closes an opentrack that was left open when it starts. If you open opentrack yourself while X-Plane runs, it
turns the camera on. The list of programs it watches is under
**Options → Game detection**; `build.sh app` adds X-Plane if the list is empty.

| Command | Action |
|---|---|
| `custom/head_tracking/toggle` | Tracking on or off |
| `custom/head_tracking/center` | Make the current head pose the neutral one |

Looking straight ahead with the W key, Ctrl + W or the center of the yoke mode dial also centers the tracking.

The keyboard profiles of this repository bind **Option + H** to the toggle, in every aircraft. Command + H is not used,
because macOS hides the app with it. **W** already centers, so the center command has no key of its own.

## Profile

The camera is set to **1280×720 at 60 fps** with a 78° diagonal field of view. The C922 gives 60 fps only at
that size. In low light its automatic exposure can lower the real rate, so light the face from the front.

| Head | View |
|---|---|
| Yaw 2° / 10° / 20° / 40° | 0° / 10° / 30° / 90° |
| Up 2° / 10° / 20° / 30° | 0° / 8° / 20° / 28°, then it stops |
| Down 2° / 6° / 12° / 20° / 28° | 0° / 6° / 24° / 48° / 66° |
| Roll | Ignored, the horizon stays level |
| Sideways 1 cm / 15 cm | 0 cm / 14 cm |
| Up or down 1 cm / 10 cm | 0 cm / 6 cm |
| Forward 2 cm / 20 cm | 0 cm / 33 cm |
| Back 2 cm / 20 cm | 0 cm / 40 cm |

These curves are in `HeadTracking/curves.txt`, in the X-Plane plugins folder, and not under **Mapping** in opentrack: the
profile turns opentrack's own curves off. opentrack applies them around the pose it saw when it started, so `W` could
center the view and still leave the head in the steep part of a curve. The plugin applies them around the pose that `W`
sets. Edit the file, then turn the tracking off and on to load it.

The view stops at 28° up because a camera below the face loses it when the head tilts back. A pose that stops changing is
held for 2 seconds before the view glides back.

The profile uses no opentrack filter: the plugin smooths the pose itself. It holds back slow changes, which are mostly
camera noise, and lets fast ones through. On a recording of a real head this cut the delay from about 0.12 to 0.07 s when
looking down and from 0.14 to 0.05 s sideways, next to opentrack's NaturalMovement filter, with a similar amount of shake.
**Output** has to be **opentrackclient 1.0**.

macOS slows down apps whose window is covered, and X-Plane in full screen covers opentrack: the view then updates about 9
times per second. `build.sh app` turns that off for opentrack (`NSAppSleepDisabled`).

The first degrees do nothing, so the panel stays still while you read it. Change the smoothing with the `smoothing` line of
`curves.txt`: higher is steadier and slower. Leave the filter in opentrack empty, or the two add up.

To remove it, delete the `HeadTracking` folder, `/Applications/opentrack.app` and the profile folder.
