#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILLS_SRC="${SCRIPT_DIR}/skills"

DRY_RUN=false
FORCE=false

usage() {
  cat <<'EOF'
Usage: install.sh [--dry-run] [--force] [-h|--help]

Idempotently symlink all skills from ./skills/<name> into:
  - $HOME/.agents/skills/<name>
  - $HOME/.claude/skills/<name>         (when $HOME/.claude exists)
  - $HOME/.codex/skills/<name>          (when $HOME/.codex exists)
  - $HOME/.gemini/config/skills/<name>  (when $HOME/.gemini/config exists)
  - $HOME/.config/opencode/skills/<name> (when $HOME/.config/opencode exists)

Options:
  --dry-run   Print planned actions without modifying the filesystem
  --force     Replace existing non-symlink files/directories (backing up first)
  -h, --help  Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run|-n)
      DRY_RUN=true
      shift
      ;;
    --force|-f)
      FORCE=true
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "Unknown option: $1" >&2
      usage >&2
      exit 1
      ;;
  esac
done

if [[ ! -d "$SKILLS_SRC" ]]; then
  echo "Error: skills directory not found at $SKILLS_SRC" >&2
  exit 1
fi

run_cmd() {
  if $DRY_RUN; then
    echo "[dry-run] $*"
  else
    "$@"
  fi
}

link_skill() {
  local src="$1"
  local dest_dir="$2"
  local skill_name
  skill_name="$(basename "$src")"
  local dest="${dest_dir}/${skill_name}"

  if [[ ! -d "$dest_dir" ]]; then
    run_cmd mkdir -p "$dest_dir"
  fi

  if [[ -L "$dest" ]]; then
    local current_target
    current_target="$(readlink "$dest")"
    if [[ "$current_target" == "$src" ]]; then
      echo "OK (already linked): $dest -> $src"
      return 0
    fi
    echo "Updating symlink: $dest -> $src (was $current_target)"
    run_cmd ln -sfn "$src" "$dest"
  elif [[ -e "$dest" ]]; then
    if $FORCE; then
      local backup="${dest}.bak.$(date +%Y%m%d%H%M%S)"
      echo "Backing up existing path: $dest -> $backup"
      run_cmd mv "$dest" "$backup"
      echo "Linking: $dest -> $src"
      run_cmd ln -s "$src" "$dest"
    else
      echo "SKIP (existing non-symlink at $dest; re-run with --force to replace)" >&2
      return 1
    fi
  else
    echo "Linking: $dest -> $src"
    run_cmd ln -s "$src" "$dest"
  fi
}

TARGET_DIRS=("${HOME}/.agents/skills")

if [[ -d "${HOME}/.claude" ]]; then
  TARGET_DIRS+=("${HOME}/.claude/skills")
fi

if [[ -d "${HOME}/.codex" ]]; then
  TARGET_DIRS+=("${HOME}/.codex/skills")
fi

if [[ -d "${HOME}/.gemini/config" ]]; then
  TARGET_DIRS+=("${HOME}/.gemini/config/skills")
fi

if [[ -d "${HOME}/.config/opencode" ]]; then
  TARGET_DIRS+=("${HOME}/.config/opencode/skills")
fi

status=0
for skill_dir in "${SKILLS_SRC}"/*; do
  [[ -d "$skill_dir" ]] || continue
  [[ -f "${skill_dir}/SKILL.md" ]] || continue

  for target_dir in "${TARGET_DIRS[@]}"; do
    if ! link_skill "$skill_dir" "$target_dir"; then
      status=1
    fi
  done
done

exit "$status"
