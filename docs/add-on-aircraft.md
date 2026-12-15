# Add-on aircraft

Third-party aircraft used with this kit, besides the Laminar Research aircraft that ship with X-Plane 12. Their files
are **not** in this repository: each keeps its author's license and is downloaded from its official page. The
repository holds only what this kit adds to them (control profiles, xlua scripts, checklists, notes).

| Aircraft | Author | Price | License | Official download | Install to | Status |
|---|---|---|---|---|---|---|
| Cessna 152 | ZL Simulation | Free | CC BY-NC 4.0 | [github.com/zeta976/Cessna-152](https://github.com/zeta976/Cessna-152) | `$XPLANE_ROOT/Aircraft/Cessna 152 ZL` | Installed, yoke profile and scripts in `hardware/logitech-pro-flight-yoke` |
| Robin DR401 CDI 155 | Aerobask | Free | Author's freeware terms (see the download page) | [x-plane.org file 45373](https://forums.x-plane.org/index.php?/files/file/45373-aerobask-robin-dr401-cdi-155/), linked from [aerobask.com](https://www.aerobask.com/dr401.php) | `$XPLANE_ROOT/Aircraft/` (folder from the package) | Planned, needs an x-plane.org account to download |
| Boeing 737-800X (Zibo mod) | Zibo and contributors | Free | Freeware mod of the Laminar 737-800, author's terms | Zibo thread on the x-plane.org forums, the Zibo Discord or the Skunkcrafts Updater (account needed) | `$XPLANE_ROOT/Aircraft/` (folder from the package) | Planned, needs the Laminar Boeing 737-800 installed |
| Diamond DA40NG | RealSimGear | Paid | Commercial | [realsimgear.com](https://www.realsimgear.com/) | `$XPLANE_ROOT/Aircraft/` | Planned |

`$XPLANE_ROOT` is the X-Plane 12 folder (for a Steam install on macOS,
`~/Library/Application Support/Steam/steamapps/common/X-Plane 12`). Quit X-Plane before installing, and clear the macOS
quarantine flag on each new aircraft folder so its plugins load:

```bash
xattr -dr com.apple.quarantine "$XPLANE_ROOT/Aircraft/<aircraft folder>"
```

Check that every plugin binary in a new aircraft runs natively on Apple Silicon: `lipo -info` on each `mac.xpl` or
`mac_x64/*.xpl` must list `arm64`. A binary that lists only `x86_64` does not load in native X-Plane 12.

## Cessna 152 (ZL Simulation)

- Version: the `main` branch of the GitHub repository (no releases are published). Download it as a ZIP from the
  repository page. Unzip it with Finder or `ditto -x -k`: `unzip` fails on the accented livery name
  `Policía Nacional PNC-0261`.
- Systems run in **XTLua** (`plugins/xtlua`). The bundled `plugins/xtlua/64/mac.xpl` is Intel-only, so on Apple Silicon
  the aircraft loads with dead systems (alternator, lights, flaps, circuit breakers). Fix: take the universal build from
  the [XTLua repository](https://github.com/mSparks43/XTLua) (`deploy/xtlua`) and, with X-Plane closed, copy its
  `64/mac.xpl`, `init.lua` and `init/init.lua` over the aircraft's files. The new `init/init.lua` only adds functions,
  so the aircraft scripts keep working. Running X-Plane under Rosetta is the other way out.
- The yoke scripts are xlua scripts. Copy the Laminar xlua plugin (`init.lua` and the `*_x64` folders) from
  `Aircraft/Laminar Research/Cessna 172 SP/plugins/xlua` to `Aircraft/Cessna 152 ZL/plugins/xlua`, then the scripts
  listed in `hardware/logitech-pro-flight-yoke/README.md` to its `scripts/` folder. xlua and XTLua have different
  plugin signatures and load side by side.
- Link the **Cessna 152** joystick profile once in **Settings → Joystick → profile** with the aircraft loaded.

## Robin DR401 CDI 155 (Aerobask)

A four-seat wooden Robin with a Centurion diesel engine, a glass cockpit and electric trim and flaps. Not installed
yet: record the version, check the plugins with `lipo -info` and add its yoke profile when it is.

## Boeing 737-800X (Zibo mod)

Builds on the Laminar Boeing 737-800, which must stay installed. Not installed yet: record the version and any patch
applied, and check the plugins with `lipo -info` when it is. Updates come as full packages or patches from the same
sources.
