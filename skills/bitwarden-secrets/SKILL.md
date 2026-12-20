---
name: bitwarden-secrets
description: Retrieve, create, rotate, or store passwords, API keys, tokens, passphrases, SSH keys, and recovery secrets using the Bitwarden MCP server with mandatory vault syncing, scoped folder lookups, and zero plaintext leaks.
---

# Bitwarden Secrets Workflow

Use this skill whenever you need to retrieve, create, rotate, or store a password, API key, token, passphrase, SSH key, or recovery secret via the Bitwarden MCP server.

Bitwarden is the single source of truth for secret values. If you also maintain a private knowledge base or pointer docs for non-secret metadata (service URLs, usernames, API recipes, variable names, folder and item names), consult those pointers alongside Bitwarden, never as a substitute for it.

## Mandatory Sync Workflow

Follow these steps in order:

1. **Check vault status:** Run `bitwarden:status`.
   - If the vault is `locked` on an interactive desktop host, `bitwarden:unlock` can prompt via the native OS password dialog without exposing the master password to the LLM.
   - In headless or non-interactive environments (or if the local MCP wrapper reports a missing or stale session), instruct the user to refresh their local `BW_SESSION` via `bw unlock --raw` or their local unlock helper (for example `~/.local/bin/bitwarden-mcp-unlock`).
   - Never ask the user to paste their Bitwarden master password into plain chat.
2. **Sync before reading:** Run `bitwarden:sync` **before** searching or reading secrets so edits made on other devices are current.
3. **Discover folder IDs dynamically:** Run `bitwarden:list(type="folders")` to resolve folder IDs at runtime rather than hard-coding vault UUIDs. Consult the user's private knowledge base or pointer docs (if available) to confirm item names and non-secret metadata.
4. **Fetch narrowly:** Use `bitwarden:list(type="items", folderid="<folder-id>", search="<query>")` (also supports `url` and `collectionid` filters) or `bitwarden:get(object="item", id="<item-id>")` (or narrower `object` selectors like `username`, `password`, `uri`, `totp`, `notes`) for a specific item. Avoid broad, unfiltered vault dumps.
5. **Sync after writing:** Immediately after any mutation (`bitwarden:create_item`, `bitwarden:edit_item`, `bitwarden:delete`, `bitwarden:restore`, or `bitwarden:move`), run `bitwarden:sync` so changes push to Bitwarden Cloud.

## Structuring and Enriching Items

Enrich every vault item as completely as possible when applicable so browser autofill, `bitwarden:list(type="items", url="...")` lookups, and operational context work reliably:

- **Always assign a folder:** Never leave an item in `No Folder`. Note that `bitwarden:list` filters with lowercase `folderid`, while `bitwarden:create_item` and `bitwarden:edit_item` take camelCase `folderId` (and `create_item` requires `name` plus `type`: `1` Login, `2` Secure Note, `3` Card, `4` Identity).
- **Prefer Login (`type: 1`) over bare Secure Notes whenever URLs or identifiers apply:** Store service logins, admin credentials, and API/service tokens tied to a host or endpoint as `type: 1` (Login) rather than `type: 2` (Secure Note) whenever a URL, username, client ID, or TOTP applies. Reserve `type: 2` (Secure Note) for standalone secrets without an endpoint or account (such as SSH keys or recovery codes).
- **Always provide all applicable URLs in `login.uris` (including private URLs):**
  - Include every relevant public, private, internal, LAN/VPN, or admin/API URL where the credential is used (for example both `https://<public-host>` and `https://<private-host>:<port>`), whenever applicable.
  - Set `match` thoughtfully per URI when needed (`0` Domain, `1` Host including port, `2` Starts With, `3` Exact, `4` RegEx, `5` Never). Use `1` (Host) or `2` (Starts With) for internal hosts that share a hostname/IP across multiple ports or paths so entries do not collide.
- **Populate every applicable structured field:** Fill in `login.username` (email, username, account ID, or client ID), `login.password` (password, token, or API secret), `login.uris`, and `login.totp` (when MFA/TOTP applies). Never dump passwords or URLs solely into `notes`.
- **Preserve and enrich on updates:** Before calling `bitwarden:edit_item`, fetch the current item with `bitwarden:get(object="item", id="...")` so you preserve existing `login.uris` and fields while adding missing private/public URLs, username, TOTP, or notes.
- **Generate strong passwords:** Use `bitwarden:generate` (for example `length: 32, lowercase: true, uppercase: true, number: true`, or `passphrase: true` with `words`/`separator`) when creating or rotating passwords and API secrets.
- **Write rich, non-secret `notes`:** Record useful non-secret operational metadata (service role, auth header or scheme, target stack/host, environment variable name, rotation/scope notes, and any matching private knowledge base pointer path), and keep matching pointer docs up to date if the user maintains one.

## Strict Hygiene Rules

- **Never leak secret values:** Never print, echo, log, commit, or duplicate literal passwords, API keys, tokens, passphrases, recovery codes, or private keys into chat replies, Git repositories, or non-vault documents.
- **Stay out of unrelated folders:** Never browse unrelated personal, family, or financial folders unless the user explicitly asks for a specific item there.
