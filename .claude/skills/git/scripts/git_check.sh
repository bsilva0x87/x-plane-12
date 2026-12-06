#!/usr/bin/env bash
# Deterministic checks for the x-plane-12 git workflow. Read-only: it never logs in,
# pushes, commits or changes config; it only reports and suggests commands.
#
# Usage:
#   git_check.sh gh               gh installed, authenticated, scopes, repo access, SSH, identity
#   git_check.sh branch           current branch is a valid <type>/<kebab> work branch (not main)
#   git_check.sh staged           staged diff free of personal data and machine-specific paths
#   git_check.sh message <file>   commit message or PR title follows the house rules ("-" = stdin)
#   git_check.sh all              gh + branch + staged
#
# Exit code: 0 = all good, 1 = something blocks the step, 2 = usage error.

set -uo pipefail

TYPES='feat|fix|refactor|perf|docs|test|style|chore|build|ci|revert'
fail=0
ok()   { printf '  ok    %s\n' "$*"; }
warn() { printf '  warn  %s\n' "$*"; }
bad()  { printf '  FAIL  %s\n' "$*"; fail=1; }
fix()  { printf '        -> %s\n' "$*"; }

check_gh() {
  echo "gh CLI"
  if ! command -v gh >/dev/null 2>&1; then
    bad "gh is not installed"
    fix "brew install gh   (or see https://cli.github.com)"
    return
  fi
  ok "$(gh --version | head -1)"

  local status
  status=$(gh auth status --hostname github.com 2>&1)
  if ! grep -q "Logged in to github.com" <<<"$status"; then
    bad "gh is not authenticated on github.com"
    fix "gh auth login --hostname github.com --git-protocol ssh --web"
    return
  fi
  local account protocol scopes
  account=$(sed -nE 's/.*Logged in to github.com account ([^ ]+).*/\1/p' <<<"$status" | head -1)
  protocol=$(sed -nE 's/.*Git operations protocol: ([a-z]+).*/\1/p' <<<"$status" | head -1)
  scopes=$(sed -nE "s/.*Token scopes: (.*)/\1/p" <<<"$status" | head -1)
  ok "authenticated as $account (git protocol: ${protocol:-unknown})"

  for s in repo read:org; do
    if grep -q "'$s'" <<<"$scopes"; then ok "token scope $s"; else
      bad "token scope $s missing (needed for push, PRs and checks)"
      fix "gh auth refresh --hostname github.com --scopes repo,read:org"
    fi
  done
  if grep -q "'workflow'" <<<"$scopes"; then ok "token scope workflow"; else
    warn "token scope workflow missing (only needed to change .github/workflows)"
    fix "gh auth refresh --hostname github.com --scopes workflow"
  fi

  if ! gh api user --silent >/dev/null 2>&1; then
    bad "GitHub API call failed (network, expired token or revoked session)"
    fix "gh auth refresh --hostname github.com   or   gh auth login --web"
    return
  fi
  ok "GitHub API reachable"

  local remote slug perm
  remote=$(git remote get-url origin 2>/dev/null)
  if [ -z "$remote" ]; then
    warn "no origin remote: PRs can only be drafted, not created"
    fix "gh repo set-default   or   git remote add origin git@github.com:<owner>/<repo>.git"
  else
    slug=$(sed -E 's#(git@github.com:|https://github.com/)##; s#\.git$##' <<<"$remote")
    perm=$(gh repo view "$slug" --json viewerPermission -q .viewerPermission 2>/dev/null)
    case "$perm" in
      ADMIN|MAINTAIN|WRITE) ok "repo $slug, permission $perm" ;;
      "") bad "cannot read repo $slug with this token"; fix "gh auth status; check the account owns or can access $slug" ;;
      *) bad "repo $slug permission is $perm (push needs WRITE)"; fix "ask the owner for write access or work from a fork" ;;
    esac
  fi

  if [ "$protocol" = "ssh" ] || grep -q '^git@' <<<"$remote"; then
    local ssh_out
    ssh_out=$(ssh -T -o BatchMode=yes -o ConnectTimeout=6 git@github.com 2>&1)
    if grep -q "successfully authenticated" <<<"$ssh_out"; then ok "SSH key accepted by github.com"; else
      bad "SSH to github.com failed: $(head -1 <<<"$ssh_out")"
      fix "gh ssh-key add ~/.ssh/id_ed25519.pub   (create one with: ssh-keygen -t ed25519)"
      fix "or switch to HTTPS: gh auth setup-git && git remote set-url origin https://github.com/$slug.git"
    fi
  else
    if git config --get-regexp '^credential\..*helper' 2>/dev/null | grep -q gh; then ok "git uses gh as HTTPS credential helper"; else
      warn "git HTTPS credentials are not wired to gh"
      fix "gh auth setup-git"
    fi
  fi

  local email expected id login
  email=$(git config user.email)
  id=$(gh api user -q .id 2>/dev/null); login=$(gh api user -q .login 2>/dev/null)
  expected="${id}+${login}@users.noreply.github.com"
  if [ "$email" = "$expected" ]; then ok "commit identity $email"; else
    bad "commit e-mail is '${email:-unset}', not the GitHub noreply address"
    fix "git config user.name \"$login\" && git config user.email \"$expected\""
  fi
}

check_branch() {
  echo "branch"
  local b
  b=$(git branch --show-current)
  if [ -z "$b" ]; then bad "detached HEAD"; fix "git switch -c <type>/<kebab-description>"; return; fi
  if [ "$b" = "main" ]; then
    bad "on main: work happens on a branch and lands through a pull request"
    fix "git switch -c <type>/<kebab-description>   (carries uncommitted work with you)"
    return
  fi
  if grep -Eq "^($TYPES)/[a-z0-9]+(-[a-z0-9]+)*$" <<<"$b"; then ok "$b"; else
    bad "'$b' does not match <type>/<kebab-description>"
    fix "git branch -m <type>/<kebab-description>   types: ${TYPES//|/, }"
  fi
  if [ -n "$(git status --porcelain)" ]; then warn "working tree has uncommitted changes"; fi
}

check_staged() {
  echo "staged changes"
  local diff
  diff=$(git diff --cached -U0 --no-color -- . ':(exclude)*.png' ':(exclude)*.pdf' ':(exclude)*.sit' ':(exclude)*.onnx' | grep '^+' | grep -v '^+++')
  if [ -z "$diff" ]; then warn "nothing staged"; return; fi
  local hits
  hits=$(grep -nE '/Users/[A-Za-z0-9._-]+|/home/[A-Za-z0-9._-]+|C:\\Users\\|[A-Za-z0-9._%+-]+@(gmail|hotmail|outlook|yahoo|icloud)\.com|([0-9A-Fa-f]{2}:){5}[0-9A-Fa-f]{2}|^\+[[:space:]]*Co-Authored-By: *Claude|^\+[[:space:]]*(🤖 )?Generated with \[Claude' <<<"$diff" \
    | grep -v 'my-personal-email@gmail.com' | grep -v '00:00:00:00:00:00' | head -10)
  if [ -n "$hits" ]; then
    bad "staged diff contains personal data, home paths, device addresses or AI attribution:"
    sed 's/^/        /' <<<"$hits"
    fix "replace with generic values (~, \$XPLANE_ROOT, my-personal-email@gmail.com) and re-stage"
  else
    ok "no personal data, home paths or AI attribution in the staged diff"
  fi
  local big
  big=$(git diff --cached --name-only -z | xargs -0 -I{} sh -c 'test -f "{}" && s=$(wc -c <"{}") && [ "$s" -gt 52428800 ] && echo "{} ($((s/1048576)) MB)"' 2>/dev/null)
  if [ -n "$big" ]; then warn "files over 50 MB (GitHub warns; consider Git LFS): $big"; fi
}

check_message() {
  echo "message"
  local src="${1:--}" msg subject
  if [ "$src" = "-" ]; then msg=$(cat); else msg=$(cat "$src"); fi
  subject=$(head -1 <<<"$msg")
  if grep -Eq "^($TYPES)(\([a-z0-9-]+\))?!?: [a-z0-9\`].*[^.]$" <<<"$subject"; then ok "subject: $subject"; else
    bad "subject must be 'type(scope): lowercase imperative description' without a trailing period: $subject"
  fi
  local n=${#subject}
  if [ "$n" -gt 72 ]; then bad "subject is $n chars (max 72)"; elif [ "$n" -gt 50 ]; then warn "subject is $n chars (aim for 50)"; fi
  if [ "$(sed -n 2p <<<"$msg")" != "" ] && [ "$(wc -l <<<"$msg")" -gt 1 ]; then bad "line 2 must be blank (subject, blank line, body)"; fi
  if grep -Eiq 'co-authored-by: *(claude|.*anthropic)|generated with \[?claude|🤖' <<<"$msg"; then bad "AI attribution is not allowed"; fi
  if LC_ALL=C grep -q '[^ -~]' <<<"$subject"; then warn "subject has non-ASCII characters (repo is en-US)"; fi
}

case "${1:-}" in
  gh) check_gh ;;
  branch) check_branch ;;
  staged) check_staged ;;
  message) check_message "${2:--}" ;;
  all) check_gh; echo; check_branch; echo; check_staged ;;
  *) sed -n '2,12p' "$0"; exit 2 ;;
esac
exit $fail
