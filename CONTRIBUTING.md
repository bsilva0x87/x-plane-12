# How to contribute

This kit evolves continuously: each flight in the sim produces feedback, and the feedback becomes small,
reviewable changes. Contributions follow the same loop.

## Before you start

- Read [`AGENTS.md`](AGENTS.md): it holds the project rules (language, SBBI-based missions, units, C172-first rollout).
- Read the [notices](#notices) below about third-party files, the club logo and the checklists.
- Open an issue first for anything larger than a fix, so the change can be discussed.

## Workflow

1. Fork the repository and create a branch: `feat/<topic>`, `fix/<topic>` or `docs/<topic>`.
2. Make the change. Keep it focused on one topic.
3. Test it:
   - Instructor: `cd instructor && python3 instructor.py demo c172 --mudo` must finish with a debrief and no traceback.
     Run it for every aircraft you touched.
   - In the sim: fly the affected phase with `instructor.py voar <aircraft>` and describe what you checked in the PR.
   - Checklists: build with `skills/aircraft-checklist/scripts/build_checklist.py <aircraft.json> --preview <dir>`
     and look at every page.
4. Commit with [Conventional Commits](https://www.conventionalcommits.org/), in English, imperative mood:
   `feat(instructor): add crosswind callout on final`, `fix(voice): ...`, `docs: ...`.
5. Open a pull request describing what changed, how it was tested, and anything not verified in the sim.

## Conventions

- **Language:** everything in the repo is en-US. Exceptions by design: the instructor's spoken text and narration
  (pt-BR) and checklist notes (pt-BR). Checklist items keep POH English wording.
- **New instructor features** ship to the C172 first (`"instrucao_v2": true` in `instructor/profiles.json`) and are
  replicated to other aircraft only after sim validation.
- **Numbers:** POH values first; when the sim differs, keep the POH value and note the difference. Mark anything uncertain.
- **Spoken units:** always say the unit (ft, kt, NM, °, MHz, hPa, inHg).
- **Do not commit:** navigation data (X-Plane / Navigraph), plugin binaries, `.venv`, caches, personal data.
- **New contributors:** add yourself to [`CONTRIBUTORS.md`](CONTRIBUTORS.md) in your first pull request.

## Notices

- **Third-party files and plugins.** Most of the tools this kit relies on are open source (for example the Piper TTS
  engine and its pt-BR voices, trained on CC0 datasets, and most plugins listed in `plugins/README.md`).
  Each keeps its own license; check it before redistributing anything.
- **Club logo.** The Aeroclube do Paraná logo in `resources/branding/` is copyrighted by its owner. It is included
  only to give the checklists a realistic flight-school context. Contributors must not reuse, modify or distribute it
  outside this project, or use it in any way that suggests endorsement by the club.
- **Checklists are not for real-world use.** No checklist in this repository is valid for professional and/or
  commercial use, nor for real flight operations. They are simulation training aids for X-Plane only; always use the
  manufacturer's POH/AFM and your organization's approved procedures.

## License of contributions

By contributing you agree that your contribution is licensed under CC BY-NC-SA 4.0, like the rest of the original
content (see [LICENSE.md](LICENSE.md)). Do not submit third-party material you have no right to share.
