#!/usr/bin/env bash
# find_latest_release_tag.sh — newest matching git tag in an app repo.
# Adapted for HQ: run ON THE VM inside the app repo (the SSH key lives there),
# e.g.  cd /srv/repos/king-prawn-app && \
#       /srv/repos/hq/vm-hq-core/skills/final-release-review/scripts/find_latest_release_tag.sh origin 'v*'
# Falls back to `git ls-remote --tags` when the local repo has no tags yet,
# and says so plainly (king-prawn-app had 0 tags as of 2026-12-10) instead of
# inventing one — the caller then names an explicit base commit.
set -euo pipefail

remote="${1:-origin}"
pattern="${2:-v*}"

# Sync tags from the remote to ensure the latest release tag is available locally.
git fetch "$remote" --tags --prune --quiet 2>/dev/null || true

latest_tag=""
latest_tag=$(git tag -l "$pattern" --sort=-v:refname | head -n1 || true)

if [ -z "$latest_tag" ]; then
  # No local tag matched. Ask the remote directly (works in a bare/shallow
  # checkout); still prints nothing matching -> caller uses a named commit.
  url=$(git remote get-url "$remote" 2>/dev/null || true)
  if [ -n "$url" ]; then
    latest_tag=$(git ls-remote --tags "$url" 2>/dev/null \
      | awk '{print $2}' | sed 's#refs/tags/##; s#\^{}$##' \
      | grep -E "^${pattern//\*/.*}$" | sort -V | tail -n1 || true)
  fi
fi

if [ -z "$latest_tag" ]; then
  echo "No tags found matching pattern '$pattern' on remote '$remote'." >&2
  echo "Use an explicit base commit for this review; do not invent a tag." >&2
  exit 1
fi

echo "$latest_tag"
