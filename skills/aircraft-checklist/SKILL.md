---
name: aircraft-checklist
description: Build professional, POH-based aircraft checklists (cold & dark / dark start through shutdown, plus emergency memory items and speeds) adapted to X-Plane 12, rendered as a black & white monospace PDF with the Aeroclube do Paraná logo and saved into the PP-A repo's outputs/checklists folder. Use this whenever the user wants a checklist, checklist de voo, cold start / dark start / partida a frio procedure, quick reference card or emergency card for any aircraft (Cessna 172SP, 152, Citation, Baron, King Air, airliners, add-ons), wants to update or revise an existing one, or asks for something to read on the AviTab tablet in X-Plane — even if they don't say "skill" or "PDF".
---

# Aircraft checklist (X-Plane 12 → AviTab)

Produce a checklist a real flight school would accept: POH wording and order, challenge → RESPONSE format, then small notes saying where X-Plane 12 differs. The pilot reads it on the AviTab tablet inside the sim, so it is A5 portrait, high-contrast and legible at small sizes.

## Files

- `go run scripts/build_checklist.go <aircraft.json> [--out-dir DIR] [--html-only] [--preview DIR]` renders JSON to PDF through headless Chrome. Standard library only (Go is already required by the repo). The default output is the repo's `outputs/checklists/` (this skill lives in the PP-A repo and `~/.claude/skills/aircraft-checklist` is a symlink to it); without the repo it falls back to the AviTab charts folder when that plugin is installed, else `~/Documents/X-Plane Checklists/`. Set `CHECKLIST_OUT_DIR` to override it, or `XPLANE_ROOT` if the sim lives somewhere else.
- `assets/checklist.css` holds the look: B&W/grayscale, SF Mono (regular/bold/italic/heavy-italic) with Menlo/Courier fallback, black section bars, hatched frames for emergencies.
- The club logo (black on transparent) is a repo resource: `resources/branding/logo-aeroclube-pr.png` (the script also accepts one in `assets/`).
- `aircraft/<id>.json` holds one data file per aircraft. `aircraft/c172sp.json` is the reference model: copy its structure and tone.
- `references/data-schema.md` documents the JSON fields and item types.

## Workflow

1. **Identify the exact airframe and sim variant.** List the aircraft folder in `X-Plane 12/Aircraft/...` and note the `.acf` variants, e.g. steam vs G1000. The procedures differ: STBY BATT, a split avionics switch, carb heat vs fuel injection, primer vs electric pump.
2. **Research, POH first.**
   - Search the web for the manufacturer POH/AFM Section 3 (Emergency) and Section 4 (Normal), plus a couple of flight-school checklists for cross-checking.
   - Then read the manual that ships with the sim aircraft (often a PDF in its folder; extract it with `pdftotext -layout`). The sim manual tells you what is modelled and how, but it simplifies, so the POH sets wording, order and numbers.
   - When the two disagree, use the POH value and add an `xp` note naming the difference. Example: run-up at 1800 RPM in the POH vs 1700 in the X-Plane manual.
3. **Write `aircraft/<id>.json`.**
   - Keep the professional phase order: 00 Sim Setup (cold & dark: "Start with engines running" unchecked) → Preflight cabin → Exterior → Before start → Start (normal, then hot/flooded) → After start → Taxi → Run-up → Takeoff (normal/short) → Climb → Cruise → Descent → Before landing → Landing (normal/short/go-around) → After landing → Shutdown & securing.
   - Then add the emergency blocks (E1…), then a speeds/limits table.
   - Items use POH English wording ("Mixture … IDLE CUTOFF") because that is how aeroclubs train and call out. Notes are in Portuguese for this user.
   - Mark memory items with `"memory": true`. Each one is the first action under stress; keep them few.
   - Add `hw` notes only for the user's own hardware bindings, and only when they help at that step. Their current yoke mapping is in Claude's memory file `yoke-button-map`. Without that file, leave `hw` notes out.
   - Keep items that have no effect in the sim, such as the control lock or sumps. The point is to build the real habit, and the disclaimer says so.
4. **Build and look at it.** Run the script with `--preview <scratch dir>`, view the PNG pages, and fix anything that overflows, any orphaned header, or any page that is half empty because one block is too long. Use `page_break` on a block to start a new phase on a fresh page. Keep blocks short enough to fit one page, since AviTab readers flip pages rather than scroll.
5. **Report** the PDF path (repo `outputs/checklists/`), the sources used, and every place where you chose the POH over the sim manual.

## Quality bar

- Never put a side stripe (`border-left`/`border-right`) on a gray-filled block. The user rejects that callout look. Emphasis comes from type weight, an inverted chip, full outlines or horizontal rules; memory items already use the inverted number chip.

- Get numbers right, not just plausible: V-speeds, RPM, temperatures and pressures come from the POH for that exact model and weight. If a value is uncertain, say so in a note rather than inventing one.
- Write responses as one or two words in caps (SET, OFF, CHECK, 1800 RPM). Put any explanation in a note, never in the response.
- One checklist per aircraft variant. Name the file `<SHORT> - Checklist Normal e Emergencia (Cold & Dark).pdf`, using ASCII-safe names because AviTab lists files by name.
- Bump `revision` (REV n · date) whenever the content changes.
