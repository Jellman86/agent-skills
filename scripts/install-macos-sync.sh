#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
SYNC_SCRIPT="${REPO_ROOT}/scripts/sync.sh"

LABEL="${AGENT_SKILLS_LAUNCHD_LABEL:-com.agent-skills.sync}"
INTERVAL="${AGENT_SKILLS_SYNC_INTERVAL:-900}"
PLIST_DIR="${HOME}/Library/LaunchAgents"
PLIST_PATH="${PLIST_DIR}/${LABEL}.plist"
LOG_PATH="${HOME}/Library/Logs/agent-skills-sync.log"

DRY_RUN=false
UNINSTALL=false

usage() {
  cat <<'EOF'
Usage: install-macos-sync.sh [--dry-run] [--uninstall] [-h|--help]

Install (or remove) a per-user macOS launchd LaunchAgent that periodically
runs scripts/sync.sh (safe fast-forward pull + install.sh) at login and
every 900 seconds (15 minutes).

Options:
  --dry-run    Print planned actions without modifying launchd or files
  --uninstall  Unload and remove the LaunchAgent plist
  -h, --help   Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
  case "$1" in
    --dry-run|-n)
      DRY_RUN=true
      shift
      ;;
    --uninstall)
      UNINSTALL=true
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

if [[ "$(uname -s)" != "Darwin" ]]; then
  echo "Error: install-macos-sync.sh only supports macOS (launchd)." >&2
  exit 1
fi

UID_NUM="$(id -u)"

if $UNINSTALL; then
  if $DRY_RUN; then
    echo "[dry-run] launchctl bootout gui/${UID_NUM} ${PLIST_PATH}"
    echo "[dry-run] rm -f ${PLIST_PATH}"
  else
    launchctl bootout "gui/${UID_NUM}" "${PLIST_PATH}" 2>/dev/null || true
    rm -f "${PLIST_PATH}"
    echo "Uninstalled ${PLIST_PATH}"
  fi
  exit 0
fi

if [[ ! -x "${SYNC_SCRIPT}" ]]; then
  echo "Error: executable sync script not found at ${SYNC_SCRIPT}" >&2
  exit 1
fi

if $DRY_RUN; then
  echo "[dry-run] mkdir -p ${PLIST_DIR} ${HOME}/Library/Logs"
  echo "[dry-run] write ${PLIST_PATH} (Interval=${INTERVAL}s -> ${SYNC_SCRIPT})"
  echo "[dry-run] launchctl bootstrap gui/${UID_NUM} ${PLIST_PATH}"
  exit 0
fi

mkdir -p "${PLIST_DIR}" "${HOME}/Library/Logs"

cat > "${PLIST_PATH}" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>${LABEL}</string>
  <key>ProgramArguments</key>
  <array>
    <string>/bin/bash</string>
    <string>${SYNC_SCRIPT}</string>
  </array>
  <key>EnvironmentVariables</key>
  <dict>
    <key>PATH</key>
    <string>/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin</string>
  </dict>
  <key>RunAtLoad</key>
  <true/>
  <key>StartInterval</key>
  <integer>${INTERVAL}</integer>
  <key>StandardOutPath</key>
  <string>${LOG_PATH}</string>
  <key>StandardErrorPath</key>
  <string>${LOG_PATH}</string>
</dict>
</plist>
EOF

launchctl bootout "gui/${UID_NUM}" "${PLIST_PATH}" 2>/dev/null || true
launchctl bootstrap "gui/${UID_NUM}" "${PLIST_PATH}"
echo "Installed and loaded ${LABEL} (${PLIST_PATH})"
echo "Logs: ${LOG_PATH}"
