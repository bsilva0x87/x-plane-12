# Reset Flight

A small X-Plane 12 plugin that restarts an approach without reloading the flight. It adds **Plugins → Reset Flight**
and the command `custom/flight/quick_reset`, which the keys profiles in this repository bind to **Option + Enter**.

X-Plane's own `sim/operation/reset_flight` (Ctrl + `;`) reloads weather, airports and aircraft, which freezes the screen
for several seconds, and each repeated key press queues another reload. This plugin moves the aircraft back over the
scenery that is already loaded.

| | What happens |
|---|---|
| Restored | Position, attitude and speed at the start of the flight, elevator trim and flaps |
| Disconnected | Autopilot |
| Left as is | Fuel, radios, engine controls, weather and time |

- The native reset runs instead when the flight started on the ground, the aircraft crashed, no engine is running, or a
  replay is on.
- Key presses are ignored while a reset is loading and for 3 s after any reset.
- X-Plane lets plugins add items to the **Plugins** menu only, not to **File** or **Flight**.

## Build and install

The binary is not in this repository. With X-Plane closed, on macOS with the Xcode command line tools:

```bash
XPLANE_ROOT="/path/to/X-Plane 12" plugins/reset-flight/build.sh
```

This writes `Resources/plugins/ResetFlight/mac_x64/ResetFlight.xpl`, for Apple Silicon and Intel. For the key, copy the
keys profiles from [`hardware/logitech-pro-flight-yoke/x-plane`](../../hardware/logitech-pro-flight-yoke/README.md), or
bind the command in **Settings → Keyboard**.

To remove it, delete the `ResetFlight` folder and unbind the key.
