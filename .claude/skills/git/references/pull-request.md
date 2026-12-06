# Pull request details

Read this when opening or editing a PR. The flow lives in `SKILL.md` section 3; this file holds the
format.

## Body template

Every prose paragraph and bullet is **one full-width line**: GitHub soft-wraps markdown, and hard
wrapping inside a heredoc turns one-word edits into ten-line diffs. Code blocks and tables keep their
line breaks. Drop optional sections instead of leaving placeholders. No emojis, no AI attribution.

```md
## Description

One paragraph: what this PR does and why it matters.

## Context

What a reviewer needs: the problem, the area touched (checklist, resources, plugins, hardware, skills, ...), constraints from the sim or the hardware.

## Changes

**Features**

- One bullet per `feat` commit or logical addition.

**Fixed**

- One bullet per `fix`.

**Improvements**

- Refactors, docs, tooling, assets.

## Testing

What ran and what did not: checklist previews, `go vet` on the renderer, situations or flight plans loaded, and whether it was flown in X-Plane. Say plainly when something was not verified in the sim.

## Notes

Optional: follow-ups, things deliberately left out, licensing (espeak-ng GPL-3), large files.

## References

Optional: issues (`Closes #12`), related PRs, docs.
```

Build **Changes** from `git log --oneline origin/main..HEAD`: `feat` → Features, `fix` → Fixed, all else →
Improvements. Wrap identifiers and paths in backticks.

## Create headless

```bash
gh pr create --base main --head "$(git branch --show-current)" \
  --title "feat(ui): compact always-on-top client" \
  --body-file - <<'EOF'
## Description

...
EOF
```

`--web` only when the user wants to finish in the browser. If `origin` is missing, draft title and body
for manual use instead of failing.

## Checklist before `gh pr create`

- `scripts/git_check.sh gh` and `branch` pass; base is `main`, head is the work branch.
- Branch pushed; title passes `scripts/git_check.sh message -`.
- Every commit on the branch appears in Changes; Testing says what was and was not verified.
- No personal data, home paths or AI attribution in title or body.
- The user saw title and body and said go.

## After

`gh pr view --web`, `gh pr checks <number>`. Edits: `gh pr edit <number> --title ... --body-file -`.
