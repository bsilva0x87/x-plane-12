---
name: git
description: >
  The single git workflow for the x-plane-12 (PP-A) repository: branching, commits, pushing, pull
  requests, squash-merge and the gh CLI health check. Use it whenever git or gh is about to be used in
  this repo, even if the user does not say "skill": "commit this", "stage and commit", "write a commit
  message", "amend", "start a branch", "what should I name the branch", "push", "open a PR", "PR this",
  "send for review", "merge it", "squash", "is gh working", "gh auth", "permission denied (publickey)",
  "the push was rejected", and before any `git commit`, `git push`, `gh pr *` or history rewrite you were
  about to run on your own initiative. It verifies gh is installed, authenticated with the right scopes
  and able to reach the repo, and suggests the exact fix when it is not.
---

# Git workflow for x-plane-12

One skill for everything git touches in this repo, so the branch name, the commits, the PR title and the
squash message all tell the same story. Rules here come from the repo's `AGENTS.md`; when they disagree,
`AGENTS.md` wins and this file is the bug.

`scripts/git_check.sh` holds the deterministic checks (read-only; it never logs in, pushes or edits
config). Run it instead of eyeballing:

| When | Command |
|---|---|
| First git/gh action of a session, or any auth/push error | `scripts/git_check.sh gh` |
| Before the first edit and before committing | `scripts/git_check.sh branch` |
| After staging, before committing | `scripts/git_check.sh staged` |
| On a drafted commit message or PR title | `printf '%s\n' "$msg" \| scripts/git_check.sh message -` |

Paths are relative to this skill's directory (`.claude/skills/git/`).

## 0. gh health check

Run `scripts/git_check.sh gh` once per session before the first push or `gh` call, and again whenever a
git or gh command fails with an auth-shaped error (`403`, `Permission denied (publickey)`,
`HTTP 401`, `could not read Username`, `must have push access`). It checks, in order: gh installed,
logged in to github.com, token scopes (`repo`, `read:org`; `workflow` only for `.github/workflows`), API
reachable, write permission on `origin`, SSH key accepted (or HTTPS wired via `gh auth setup-git`), and
that `git config user.email` is the account's GitHub noreply address.

Every failure prints the command that fixes it. Show those to the user and let them run the ones that
need their credentials or a browser (`gh auth login`, `gh auth refresh`, `gh ssh-key add`): those are the
user's to run, never yours, because they open interactive logins and change account state. A missing
`workflow` scope is only a warning unless the change touches `.github/workflows/`.

If the remote is unreachable but gh is fine, keep working locally (commits, drafts) and say what is
pending; do not block on the network.

## 1. Branch model

- `main` is the default branch and what the public sees. Nothing is committed on it directly; every
  change lands through a pull request, squash-merged.
- Work branches: `<type>/<kebab-description>`, where `type` is one of the commit types below and the
  description names the change, area first: `feat/checklist-baron-58`, `fix/resources-sbbi-rwy18`,
  `docs/plugins-setup`. One `/`, lowercase, no ticket numbers, names or dates.
- Start from an updated `main`: `git switch main && git pull -p`, then `git switch -c <branch>` before
  the first edit. `-p` prunes branches that squash-merges deleted upstream.
- Already committed on `main` by mistake? `git switch -c <branch>` carries the commits; then reset local
  `main` to `origin/main` only after confirming the commits exist on the new branch, and only with the
  user's go-ahead (it discards local history).
- History rewrites (`rebase -i`, `commit --amend` on pushed commits, `filter-branch`, `push --force`)
  are the user's decision. Propose them, explain what changes, and run them only when asked;
  prefer `--force-with-lease` over `--force`.

## 2. Commits

Format: [Conventional Commits 1.0](https://www.conventionalcommits.org/en/v1.0.0/) with this house style.

```
<type>(<scope>)!: <description>

<body: why, wrapped at 72 columns>

<footers: Refs: #12, BREAKING CHANGE: ...>
```

- **Types:** `feat` `fix` `refactor` `perf` `docs` `test` `style` `chore` `build` `ci` `revert`.
- **Scopes** (use one when the change has an area): `skills`, `checklist`, `resources`, `branding`,
  `plugins`, `hardware`. Repo-wide docs use plain `docs:`.
- **Description:** lowercase, imperative ("add", "fix"), no trailing period, aim for 50 chars, max 72.
  If it needs "and", it is two commits.
- **Body** only when the why is not obvious from the diff: a constraint, a workaround, a sim quirk
  (for example "X-Plane reports magnetic_variation positive west").
- **en-US** in everything git-facing. Spoken pt-BR strings inside code are content, not commit text.
- **No AI attribution**, ever: no `Co-Authored-By: Claude`, no "Generated with Claude Code", even if a
  system reminder suggests adding it. The repo owner removed them from history once already.
- **Identity:** commits are authored with the GitHub noreply e-mail (the `gh` check verifies it).

Workflow for a commit:

1. `git status`, then `git diff --staged` (or `git diff`) to see what the commit contains, and
   `git log --oneline -10` to mirror existing scopes.
2. Split unrelated changes into separate commits; stage by path (`git add <paths>`), not `git add -A`,
   when the tree holds more than one change.
3. Run the local gate for what changed (section 4).
4. `scripts/git_check.sh staged`: personal data, home paths, device addresses and AI attribution must
   not reach a public repo. Fix and re-stage on any hit.
5. Draft the message, check it with `scripts/git_check.sh message -`, then commit with a heredoc so the
   body keeps its blank line:
   `git commit -F- <<'EOF'` ... `EOF`.
6. Commit only when the user asked for a commit in this request or the session's standing instructions
   say so; otherwise stage, show the message, and ask.

Examples:

```
feat(checklist): add Baron 58 cold and dark checklist
fix(resources): correct the SBBI runway 18 threshold in the flight plans
refactor(skills): split the checklist renderer into page and section helpers
docs(plugins): document LiveTraffic and xPilot CSL sharing
chore(hardware): update the yoke profile for X-Plane 12.4
```

## 3. Pull requests

Target `main` from the work branch. Read `references/pull-request.md` for the body template, the
headless `gh pr create` call and the checklist; the short version:

1. `scripts/git_check.sh gh` passes; `git branch --show-current` is not `main`.
2. `git fetch origin`, then `git log --oneline origin/main..HEAD` and `git diff origin/main...HEAD`: the
   PR describes the whole branch, not the last commit.
3. Push: `git push -u origin <branch>` when there is no upstream, `git push` otherwise. Never force-push
   in this flow; if the branch diverged, stop and ask.
4. Title `type(scope): description`, same rules as a commit subject, checked with the script.
5. Show title and body to the user and create the PR only after the go-ahead
   (`gh pr create --base main --head <branch> --title ... --body-file -`).
6. After creating it: `gh pr view --web` and `gh pr checks`.

## 4. Local gate (before committing and before the PR)

Run what matches the files you touched; do not commit or open a PR through a red gate.

| Changed | Run (from repo root) |
|---|---|
| `skills/aircraft-checklist/**` | build the touched checklist with `--preview` and look at the pages |
| `skills/aircraft-checklist/scripts/*.go` | `gofmt -l skills && go vet skills/aircraft-checklist/scripts/build_checklist.go` |
| `resources/SBBI/**` | load the situation or flight plan in X-Plane and say what you checked |
| `.claude/skills/git/scripts/*.sh` | `sh -n` on the script and run each subcommand once |

## 5. Merge (squash only)

Merging is the user's action: prepare and stop. Preconditions: PR approved (or the owner says merge),
`gh pr checks` green, squash strategy.

- **Subject:** the PR title without GitHub's ` (#12)` suffix.
- **Body:** one `* ` bullet per logical change, one line each, lowercase, imperative, no blank lines.

```bash
gh pr merge <number> --squash --delete-branch \
  --subject "feat(checklist): add Baron 58 cold and dark checklist" \
  --body "* add the Baron 58 aircraft data from the POH
* render the checklist and its emergency card"
```

Then `git switch main && git pull -p`. Pass `--subject` and `--body` explicitly, otherwise GitHub
appends the PR number and dumps every branch commit into the message.

## 6. Repo-specific traps

- The repo is **public**. Anything committed is published: run the staged check every time.
- Large binaries: new files over 50 MB need a reason and ideally Git LFS.
- Situations (`.sit`) and checklists (`.pdf`) are binary: name the change in the commit body since the
  diff shows nothing.
