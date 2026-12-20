#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
BRANCH="${AGENT_SKILLS_BRANCH:-main}"

if [[ -d "${REPO_ROOT}/.git" ]]; then
  current_branch="$(git -C "${REPO_ROOT}" rev-parse --abbrev-ref HEAD)"
  if [[ "$current_branch" != "$BRANCH" ]]; then
    echo "Skipping git pull: current branch is '$current_branch' (expected '$BRANCH')."
  elif [[ -n "$(git -C "${REPO_ROOT}" status --porcelain)" ]]; then
    echo "Skipping git pull: working tree has uncommitted changes."
  else
    git -C "${REPO_ROOT}" pull --ff-only origin "$BRANCH"
  fi
fi

"${REPO_ROOT}/install.sh"
