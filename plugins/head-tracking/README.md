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
- Tracking starts by itself when opentrack starts, and glides back when opentrack stops or loses the face.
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

1. Open opentrack, pick the profile **X-Plane Head Tracking** and press **Start**. The first time, macOS asks for the camera:
   choose **Allow**, then quit and reopen opentrack.
2. Sit as you fly, look straight ahead and press **Cmd + Option + C** to center. It works with X-Plane in front.
3. Open X-Plane. **Plugins → X-Plane Head Tracking → Enabled** turns the tracking on and off.

| Command | Action |
|---|---|
| `custom/head_tracking/toggle` | Tracking on or off |
| `custom/head_tracking/center` | Make the current head pose the neutral one |

Neither is bound to a key or button; bind them in **Settings → Keyboard** or **Joystick**.

## Profile

The camera is set to **1280×720 at 60 fps** with a 78° diagonal field of view, the C922's. The C922 gives 60 fps only at
that size. In low light its automatic exposure can lower the real rate, so light the face from the front.

| Head | View |
|---|---|
| Yaw 3° / 10° / 20° / 35° | 0° / 14° / 55° / 130° |
| Pitch 3° / 10° / 25° | 0° / 16° / 60° |
| Roll | Ignored, the horizon stays level |
| Sideways 1 cm / 15 cm | 0 cm / 14 cm |
| Up or down 1 cm / 10 cm | 0 cm / 6 cm |
| Forward or back 2 cm / 20 cm | 0 cm / 22 cm |

The Accela filter smooths rotation at 1.0 and position at 0.75, below its defaults of 1.5 and 1.0, so the view follows
the head with less delay. A lower value responds faster and shakes more. **Output** has to be **opentrackclient 1.0**.

The first few degrees do nothing, so the panel stays still while you read it. Change the curves under **Mapping** and
the smoothing under the **Accela** filter in opentrack; it saves them in the profile.

To remove it, delete the `HeadTracking` folder, `/Applications/opentrack.app` and the profile folder.
