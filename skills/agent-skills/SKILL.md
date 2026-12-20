---
name: agent-skills
description: Manage, author, review, validate, and sync custom Agent Skills in the agent-skills repository across local AI harnesses and OpenKnowledge. Use when creating or updating a skill, reviewing skills against upstream docs, or syncing skills across Claude Code, Codex, Gemini/Antigravity, and OpenCode.
---

# Agent Skills Management and Sync

Use this skill whenever adding, updating, reviewing, validating, or syncing custom skills in the `agent-skills` repository across local agent harnesses.

## Core Boundaries

- **Public repository hygiene:** Treat the `agent-skills` repository as strictly public. Never commit secrets, personal emails, private hostnames/domains, LAN/Tailscale IPs, vault UUIDs/folder names, or hardcoded home paths (`/Users/<name>`). Keep private host-specific details in a private knowledge base such as OpenKnowledge (`openknowledge` skill).
- **Custom skills only:** Only add or maintain first-party custom skills in `skills/`. Do not republish third-party skills (such as vendor or marketplace skills); keep third-party skills installed separately in `~/.agents/skills/` or harness directories without overwriting them.
- **Symlink-first distribution:** Never copy custom skill folders manually into individual harness directories. Keep one canonical checkout and symlink via `./install.sh`.

## Syncing Harnesses (Pull and Link)

1. **Pull and link safely:** Run `./scripts/sync.sh` from the `agent-skills` checkout to fast-forward pull `origin/main` (skipped safely if uncommitted changes exist or off `main`) and run `./install.sh`.
2. **Verify links and hooks:** `./install.sh` configures `git config core.hooksPath .githooks` (so `pre-commit` runs `scripts/validate-skills.py` and `shellcheck` locally before committing, and `git pull`, `git checkout`, and `git commit` keep symlinks updated automatically), symlinks every `skills/<name>` into `~/.agents/skills/`, `~/.claude/skills/`, `~/.codex/skills/`, `~/.gemini/config/skills/`, and `~/.config/opencode/skills/` when present, and prunes stale symlinks whose targets in `skills/` were removed.
3. **macOS background sync (optional):** On macOS, `./scripts/install-macos-sync.sh` installs a `launchd` LaunchAgent (`com.agent-skills.sync`) to run `scripts/sync.sh` at login and every 15 minutes (`--uninstall` removes it).

## Creating or Updating a Skill

1. **Verify against upstream documentation:** Before writing or revising a skill, inspect current upstream tool schemas, CLI flags, API routes, and `agentskills.io` guidelines so instructions do not drift from actual behavior.
2. **Author `skills/<name>/SKILL.md` cleanly:**
   - Frontmatter must use simple single-line `key: value` pairs (`name` matching `^[a-z0-9-]+$` and the folder name, `<= 64` chars; single-line `description` `<= 1024` chars with no XML/HTML tags).
   - Write `description` in third-person imperative style with clear intent and keyword triggers for progressive disclosure.
   - Keep the body concise (`< 500` lines), actionable, and free of em dashes (`--` or colons instead) and private literals.
3. **Update [README.md](../../README.md):** Add or update the skill entry in the Included Skills table whenever adding, renaming, or materially changing a skill.
4. **Validate and install before committing:**
   - Run `python3 scripts/validate-skills.py` and confirm `Validation PASSED`.
   - Run `./install.sh` (or `./install.sh --dry-run` first) to verify symlinks across all local harnesses.
5. **Commit, push, and update private docs:**
   - Commit and push to `origin/main` (CI runs `validate-skills.py` and `gitleaks`).
   - If using OpenKnowledge (`openknowledge` skill), update the private skill-sync reference doc (`agents/agent-skills`) and run `openknowledge:lint` and `openknowledge:audit`.
