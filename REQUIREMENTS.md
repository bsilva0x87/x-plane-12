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
| Disk | 25 GB (X-Plane base) | 60 GB free: base install + SBBI/SBCT scenery, libraries, plugins and CSL models (~50 GB) plus ~0.5 GB for this repo and the voice environment |
| Display | 1920×1080 | 1920×1080 or higher; FOV tuned for 1080p |
| Network | Local loopback only (instructor ↔ X-Plane, UDP 49000) | Internet for real weather, LiveTraffic and VATSIM |
| Controls | Keyboard and mouse | Yoke with throttle quadrant (see `hardware/`), USB 2.0 port; rudder pedals optional |
| Audio | Speakers or headset | Headset, so the instructor and the sim are clear |

## Software

| Component | Requirement |
|---|---|
| OS | macOS 12 Monterey or newer (X-Plane also runs on Windows 10/11 64-bit and Ubuntu LTS) |
| X-Plane | 12.4 or newer |
| Instructor | Python 3.10+ (standard library only); macOS `say` and `afplay` for audio |
| Instructor voice | Python 3.12 venv with `piper-tts` (see `instructor/voice/requirements.txt`); about 300 MB |
| Checklist skill | Google Chrome or Chromium (headless PDF rendering); no pip packages |
| Plugins (optional) | See `plugins/README.md`: LiveTraffic, openSAM, xPilot, Little Xpconnect |
| Git | Git; `gh` for GitHub workflows; Git LFS recommended for the voice models (60 MB each) |

## Notes

- The instructor and its voice are **macOS-only** today (they use `say` and `afplay`). On Windows or Linux the
  instructor logic works, but audio playback needs a replacement.
- The instructor needs no X-Plane plugin; it reads datarefs over UDP on the same machine (or `--host <IP>`).
- LiveTraffic and xPilot both inject traffic: run one at a time.
