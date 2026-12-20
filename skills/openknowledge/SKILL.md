---
name: openknowledge
description: Read, search, author, organize, and validate documentation, runbooks, and non-secret pointer docs in an OpenKnowledge project using the OpenKnowledge MCP server while enforcing strict secret hygiene.
---

# OpenKnowledge Workflow

Use this skill whenever consulting, creating, updating, reorganizing, or validating documentation, runbooks, architecture notes, or non-secret pointer docs in an OpenKnowledge workspace via the OpenKnowledge MCP server.

When connected to a project that contains `.ok/`, also respect any built-in `open-knowledge*` runtime skills already loaded in your session (do not fetch them via `skills(name=...)`).

## Core Rules

- **Consult OpenKnowledge before acting:** Search and read existing runbooks, service inventories, and non-secret pointer docs before probing hosts or asking the user for service URLs, stack mappings, or vault item names.
- **Write back operational updates:** Update the relevant OpenKnowledge page whenever endpoints, architecture, deployment procedures, or non-secret pointer metadata change.
- **Prefer OpenKnowledge MCP tools for `.md`/`.mdx` files:** In projects managed by OpenKnowledge (`.ok/`), use OpenKnowledge MCP tools (`search`, `exec`, `write`, `edit`, `move`, `delete`, `links`, `lint`, `audit`) rather than raw disk reads/writes so frontmatter, wiki-links, unresolved comments, and git attribution stay intact.

## Discovery and Reading

1. **Search first:** Call `openknowledge:search` before creating a new page to avoid duplicate docs.
   - Use `intent: "omnibar"` for fast title/path/folder lookup and `"full_text"` (default) for body search; pass `semantic: false` for pure lexical matching.
   - If `search` returns `ready: false` (cold index), wait a couple of seconds and retry, or fall back to `openknowledge:exec` with `grep`.
2. **Read with `exec`:** Use `openknowledge:exec` (allowlisted read-only commands: `cat`, `ls`, `grep`, `find`, `head`, `tail`, `wc`, `sort`, `uniq`, `cut`; one command or pipe per call, no `&&`, `;`, subshells, or redirection).
   - Check `enrichedPaths` for frontmatter, backlinks/forward links, and unresolved comments. Treat unresolved comments as open human review requests and surface or address them before editing.
3. **Inspect graph context when needed:** Use `openknowledge:links` (`backlinks`, `forward`, `dead`, `orphans`, `hubs`, `suggest`) to check inbound references before moving or deleting a document.

## Authoring, Editing, and Validation

1. **Check authoring components before rich MDX:** Call `openknowledge:palette` (with `components: [...]` if expanding JSX props) before authoring canonical components (`Callout`, `Tabs`, `Accordion`, `Toggle`, `Mermaid`, etc.) or themed HTML previews. Keep literal prose delimiters (`==`, `$`, `%%`, `~~`) in inline code or backslash-escaped so they do not render unintentionally.
2. **Use the narrowest write tool:**
   - **New doc or full replacement:** Use `openknowledge:write`. Updating an existing doc with `write` requires `position: "replace" | "append" | "prepend"`.
   - **Targeted update:** Prefer `openknowledge:edit` with `document: { path, find, replace, occurrence? }` for body edits, or `document: { path, frontmatter }` for metadata merge-patches (`null` deletes a key). Never send both in one call.
   - **Rename or move:** Use `openknowledge:move` so inbound wiki-links and supported inline links stay valid without leaving stub pages.
   - **Delete carefully:** Check `openknowledge:links(kind="backlinks", document=...)` before calling `openknowledge:delete`.
3. **Handle collaborative divergence:** If `write`, `edit`, or `restore_version` emits a `content-divergence` or `disk-edit-reconciled` warning, re-read the document with `exec` before making further edits. Fix any reported `mermaid-parse-error` immediately.
4. **Lint and audit after changes:**
   - Run `openknowledge:lint(document="...", fix=true)` on edited docs to auto-fix markdownlint issues, then resolve any remaining findings.
   - Run `openknowledge:audit` (scoped with `path` for large workspaces) to catch broken internal links or frontmatter/OKF errors. Do not rewrite append-only `log.md`/`log.mdx` history to clear historical link findings.

## Strict Secret Hygiene

- **Never store secrets in OpenKnowledge:** Never write, echo, or paste plaintext passwords, API keys, tokens, passphrases, recovery codes, or private keys into OpenKnowledge documents, frontmatter, or `summary` strings (which persist in git history).
- **Keep pointer docs non-secret only:** Store only non-secret pointer metadata (service URL, username, API recipe, target environment variable name, vault folder and item name) in OpenKnowledge, and store actual secret values exclusively in the secret vault.
