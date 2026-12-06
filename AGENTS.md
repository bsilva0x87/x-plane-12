# Project rules (AGENTS.md)

Shared rules for every coding agent working in this repository (Claude Code reads them through `CLAUDE.md`).

## Language
- Everything in this repository is **en-US**: file and folder names, README, docs, comments added from now on, commit messages.
- Exception by design: the checklist notes are **pt-BR**. Checklist items keep POH English wording.
- X-Plane itself stays in en-US. Never change the sim language.

## Training
- Every mission departs from and returns to **SBBI**. Use RNAV/GPS fixes rather than VOR routing.
- Values in checklists and docs always carry units (ft, kt, NM, °, MHz, hPa, inHg).
- The heading indicator is set from the **magnetic compass**.
- X-Plane `magnetic_variation` is positive for west; magnetic = true − magvar with west negative.

## Workflow
- Checklists come from `skills/aircraft-checklist` (POH first, sim differences as notes) and are written to
  `outputs/checklists/`. The club logo is `resources/branding/logo-aeroclube-pr.png`.
- Keep `resources/SBBI/` in sync with what X-Plane uses (`Output/FMS plans`, `Output/situations`).
- Use the git skill (`.claude/skills/git`) for branches, commits, pull requests and squash merges.
- Do not commit navigation data, plugin binaries or caches.
- No personal data or machine specifics: no usernames, home paths, e-mails, hardware serials, Bluetooth addresses,
  USB location IDs or host models. Use generic paths (`~`, `$XPLANE_ROOT`) and anonymize copied config files.
- When an account or e-mail is needed in docs or examples, use the placeholder `my-personal-email@gmail.com`, and
  recommend a unique strong password kept in a password vault (Bitwarden or similar) plus two-factor authentication.
- No dates that only describe when something was done locally; checklist `revision` stamps are the exception.
- Commits follow Conventional Commits (`feat:`, `fix:`, `docs:`, `chore:`, `refactor:`), imperative, en-US.
- No AI co-author trailers (`Co-Authored-By: Claude ...`) in commit messages or PR descriptions.

## Design
- No side-stripe callouts (`border-left/right` on gray blocks) in any generated document.
