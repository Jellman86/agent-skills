# Agent Skills

Personal collection of reusable [Agent Skills](https://agentskills.io) for AI coding and operations agents (Claude Code, Codex, Gemini CLI, and Antigravity).

## Included Skills

| Skill | Description |
| --- | --- |
| [`bitwarden-secrets`](skills/bitwarden-secrets/SKILL.md) | Mandatory vault sync, scoped folder lookups, structured item storage, and zero-leak hygiene when using the Bitwarden MCP server. |
| [`dockhand-deployments`](skills/dockhand-deployments/SKILL.md) | Git-to-CI-to-Dockhand HTTP API deployment workflow for Docker Compose stacks, including read-only Docker CLI rules and secret-preserving stack env updates. |
| [`github-issues`](skills/github-issues/SKILL.md) | Complete paginated upstream GitHub issue intake, triage, ambiguity questioning, and optional fix-all workflow backed by verified proof. |
| [`openknowledge`](skills/openknowledge/SKILL.md) | Read-first, write-back, MCP tool routing, lint/audit, and zero-secret hygiene workflow for OpenKnowledge documentation and pointer docs. |
| [`prove-fix`](skills/prove-fix/SKILL.md) | Root-cause reproduction before editing and fresh real-boundary before-and-after proof for bugfixes and issue resolutions. |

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

## Validation

Run the repository validation script locally before committing:

```bash
python3 scripts/validate-skills.py
```

The validator checks:

- Valid `SKILL.md` YAML frontmatter (`name` matches directory name, single-line `description` up to 1024 characters with no XML tags, body under 500 lines).
- Privacy and security hygiene across the repository (no hardcoded user home paths, no private RFC1918/CGNAT IP addresses, no secret prefixes or private keys, no personal emails or private domain names).

GitHub Actions runs both `scripts/validate-skills.py` and `gitleaks` on every push and pull request.

## License

[MIT](LICENSE)
