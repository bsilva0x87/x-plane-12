# Requirements

Suggested hardware and software for this kit. X-Plane figures come from the official
[X-Plane 12 system requirements](https://www.x-plane.com/kb/x-plane-12-system-requirements/); the rest reflects the
plugins and tools used here.

## Hardware

| | Minimum | Recommended (reference setup) |
|---|---|---|
| CPU | 4+ cores: Intel Core i3–i9 or AMD Ryzen 3–9 | Apple Silicon, Intel i5-12600K or Ryzen 5 3500 or better |
| RAM | 8 GB | 16–24 GB or more (16 GB unified memory on Apple Silicon works for this kit) |
| GPU | Vulkan 1.3, 2 GB VRAM | 8 GB VRAM (RTX 3070 class, Intel Arc B580) or Apple Silicon GPU |
| Disk | 25 GB (X-Plane base) | 60 GB free: base install + SBBI/SBCT scenery, libraries, plugins and CSL models (~50 GB) plus ~0.1 GB for this repo |
| Display | 1920×1080 | 1920×1080 or higher; FOV tuned for 1080p |
| Network | None for offline flights | Internet for real weather, LiveTraffic and VATSIM |
| Controls | Keyboard and mouse | Yoke with throttle quadrant (see `hardware/`), USB 2.0 port; rudder pedals optional |
| Audio | Speakers or headset | Headset, for ATC and VATSIM |

## Software

| Component | Requirement |
|---|---|
| OS | macOS 12 Monterey or newer (X-Plane also runs on Windows 10/11 64-bit and Ubuntu LTS) |
| X-Plane | 12.4 or newer |
| Checklist skill | Go (runs the renderer with `go run`) and Google Chrome or Chromium (headless PDF rendering) |
| Git skill | Git, `gh` (GitHub CLI) and a POSIX shell for `scripts/git_check.sh` |
| Plugins (optional) | See `plugins/README.md`: LiveTraffic, openSAM, xPilot, Little Xpconnect |
| Git | Git; `gh` for GitHub workflows |

## Notes

- Flight plans and situations work on any platform X-Plane 12 supports; the reference setup is macOS.
- LiveTraffic and xPilot both inject traffic: run one at a time.
