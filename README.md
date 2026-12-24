# Agent Skills

Personal collection of reusable [Agent Skills](https://agentskills.io) for AI coding and operations agents (Claude Code, Codex, Gemini CLI, Antigravity, and OpenCode).

## Included Skills

| Skill | Description |
| --- | --- |
| [`agent-delegation`](skills/agent-delegation/SKILL.md) | Delegate tasks, request unbiased cross-model second opinions, and coordinate threads without overfitting briefs or hardcoding models (T3 Code aware). |
| [`agent-skills`](skills/agent-skills/SKILL.md) | Author, review against upstream docs, validate, and sync custom skills across local AI harnesses and OpenKnowledge. |
| [`bitwarden-secrets`](skills/bitwarden-secrets/SKILL.md) | Mandatory vault sync, scoped folder lookups, structured item storage, and zero-leak hygiene when using the Bitwarden MCP server. |
| [`dockhand-deployments`](skills/dockhand-deployments/SKILL.md) | Git-to-CI-to-Dockhand HTTP API deployment workflow for Docker Compose stacks, including read-only Docker CLI rules and secret-preserving stack env updates. |
| [`github-issues`](skills/github-issues/SKILL.md) | Complete paginated upstream GitHub issue intake, triage, ambiguity questioning, and optional fix-all workflow backed by verified proof. |
| [`human-writing`](skills/human-writing/SKILL.md) | Direct, natural, human-centric writing and editing style free of AI clichés, em dashes, filler, and formulaic formatting. |
| [`openknowledge`](skills/openknowledge/SKILL.md) | Read-first, write-back, MCP tool routing, lint/audit, and zero-secret hygiene workflow for OpenKnowledge documentation and pointer docs. |
| [`prove-fix`](skills/prove-fix/SKILL.md) | Root-cause reproduction before editing and fresh real-boundary before-and-after proof for bugfixes and issue resolutions. |
| [`scoped-review`](skills/scoped-review/SKILL.md) | Decompose broad UI, performance, game dev, or codebase audits into focused per-module subagent passes followed by an overarching synthesis. |

## Installation

Run the idempotent installer to symlink every skill under `skills/` into `~/.agents/skills/` and into any detected local agent harness skill directories (`~/.claude/skills/`, `~/.codex/skills/`, `~/.gemini/config/skills/`, and `~/.config/opencode/skills/`):

```bash
./install.sh
```

Preview the changes without modifying your filesystem:

```bash
./install.sh --dry-run
```

Replace existing non-symlink directories at target locations if migrating from manually copied skills:

```bash
./install.sh --force
```

## Keeping Harnesses Synced

- **Edits to existing skills:** Because every harness links directly to `skills/<name>`, edits in this checkout take effect across all harnesses immediately without re-running `./install.sh`.
- **New or removed skills via Git:** `./install.sh` configures `git config core.hooksPath .githooks`, so `git pull`, `git checkout`, and `git commit` automatically link new skills and prune removed repo symlinks (without touching third-party skills).
- **Manual safe sync:** Run `./scripts/sync.sh` to fast-forward pull `origin/main` (only when on a clean `main` checkout) and re-run `./install.sh`.
- **Automatic background sync on macOS:** Run `./scripts/install-macos-sync.sh` to install a per-user `launchd` LaunchAgent (`com.agent-skills.sync`) that runs `scripts/sync.sh` at login and every 15 minutes, so new skills pushed from another machine or worktree are pulled and linked automatically (use `--uninstall` to remove it).

## Validation

Run the repository validation script locally before committing:

```bash
python3 scripts/validate-skills.py
```

The validator checks:

- Valid `SKILL.md` YAML frontmatter (`name` matches directory name with no leading, trailing, or consecutive hyphens; single-line `description` up to 1024 characters with no XML tags; body under 500 lines).
- Every skill directory under `skills/` is indexed in `README.md`.
- Privacy and security hygiene across the repository (no hardcoded user home paths, no private RFC1918/CGNAT IP addresses, no secret prefixes or private keys, no personal emails or private domain names).

Installing via `./install.sh` also enables `.githooks/pre-commit`, which runs `scripts/validate-skills.py` (and `shellcheck` when installed) before every commit. GitHub Actions runs `scripts/validate-skills.py`, `shellcheck`, and `gitleaks` on every push and pull request.

## License

[MIT](LICENSE)
