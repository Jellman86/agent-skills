---
name: dockhand-deployments
description: Deploy, update, sync, restart, or manage environment variables and secrets for Docker Compose stacks on any Dockhand-managed host exclusively via the Dockhand HTTP API.
---

# Dockhand Deployments

Use this skill whenever deploying, updating, syncing, restarting, or modifying environment variables or secrets for Docker Compose stacks on a Dockhand-managed host.

## Core Policy

- **Dockhand HTTP API is the exclusive lifecycle plane** for all managed stacks and containers.
- **Never run raw Docker lifecycle mutations** against managed stacks or containers: no `docker compose up`, `docker compose down`, `docker compose pull`, `docker pull`, `docker restart`, `docker stop`, or `docker exec dockhand ... docker compose`. Wrapping `docker compose` inside `docker exec` still bypasses Dockhand's API and state tracking.
- **Docker CLI is strictly read-only** for managed services (`docker ps`, `docker logs`, `docker inspect`, `docker top`).
- **Throwaway exception:** Temporary custom containers created purely to validate something are allowed only if they never touch managed stacks or containers and are removed immediately after validation.
- **Never edit generated files directly:** Never modify Dockhand's generated stack copy, `.env.dockhand` files, or Dockhand's database directly.

## Proven Git -> CI -> Dockhand API Sequence

1. **Push changes and wait for CI:** Push application or Compose changes to the tracked Git branch and wait for CI tests, smoke checks, and container registry image manifest publication to succeed. Never deploy a tag before its manifest exists in the registry.
2. **Verify Dockhand health:** Call `GET https://<dockhand-host>/api/health` (or `http://127.0.0.1:3000/api/health` locally on the host). For authenticated endpoints, pass `Authorization: Bearer <token>` (for example `dh_...`) as a request header; never place tokens in URL query parameters. If checking version-specific routes on an instance with `FEAT_API_DOCS=true`, consult `/api/docs` or `/api/docs/ui`.
3. **Discover environments and Git stacks dynamically:**
   - Call `GET /api/environments` to find the target `<env-id>`.
   - Call `GET /api/git/stacks` (Git-backed stacks; distinct from `/api/stacks` for internal Compose stacks) to find the target stack `{id}` matching `stackName`, repository URL, branch, and `composePath`. Never hard-code stack or environment IDs.
   - Verify `repullImages` is `true` on the stack record before deploying (so Dockhand applies pull policy `always`).
4. **Sync Git source:**
   - Call `POST /api/git/stacks/{id}/sync` with header `Accept: application/json`.
   - Call `GET /api/git/stacks/{id}` and verify `syncStatus: "synced"`, `syncError: null`, and `lastCommit` matches the expected commit SHA.
   - Note that `syncStatus: "synced"` only confirms the Git sync step; it does not prove a deployment succeeded, so always run and verify the deploy step and live containers afterward.
5. **Deploy the stack:**
   - Call `POST /api/git/stacks/{id}/deploy` with header `Accept: application/json` and **no request body** (`Accept: application/json` requests synchronous completion instead of returning an async `jobId`).
   - On Dockhand v1.0.62+, `POST /api/git/stacks/{id}/deploy-stream` also supports `Accept: application/json` with an optional `{"expectedCommit": "<sha>"}` body (returning `409 Conflict` if the branch moved).
   - Keep the request open and wait for explicit `success: true`.
   - Handle long graceful drains (`stop_grace_period`) patiently: never kill, retry, or launch a second deployment while the first is still draining.
6. **Stack and container-level actions (when needed):**
   - List containers: `GET /api/containers?env=<env-id>`
   - Container lifecycle actions: `POST /api/containers/{id_or_name}/start?env=<env-id>`, `POST /api/containers/{id_or_name}/stop?env=<env-id>`, `POST /api/containers/{id_or_name}/restart?env=<env-id>`.
   - Stack lifecycle actions (when restarting without a Git sync): `POST /api/stacks/{stackName}/start?env=<env-id>`, `stop`, `restart` (supports `&mode=recreate`), or `down`.
7. **Post-deploy verification:**
   - Confirm the container is running and healthy via `GET /api/containers?env=<env-id>` (or read-only `docker ps` / `docker inspect`).
   - Verify the expected image tag or digest and confirm no duplicate old containers remain.
   - Check the service's public health or readiness endpoint and run a safe smoke check.
   - Inspect startup logs (`docker logs`) for errors without printing secret values.

## CRITICAL: Stack Environment Variables & Secrets Guardrail

Dockhand manages structured stack environment variables and encrypted (`isSecret: true`, stored in Dockhand's database) variables on the `/api/stacks/{stackName}/env` endpoint:

- **Correct route:** `GET /api/stacks/<stack-name>/env?env=<env-id>` and `PUT /api/stacks/<stack-name>/env?env=<env-id>`.
  - Do **not** call `/api/git/stacks/{id}/env`; that route returns `404`.
  - Distinguish this from `GET /api/stacks/<stack-name>/env/raw?env=<env-id>` (raw `.env` text) and `/api/git/stacks/{id}/env-files` (`.env` files in the cloned Git repository).
- **Full REPLACE semantics with masked reads:**
  - `PUT /api/stacks/<stack-name>/env?env=<env-id>` **replaces the entire variable set** for that stack.
  - `GET /api/stacks/<stack-name>/env?env=<env-id>` returns masked `"***"` for existing variables where `isSecret: true`.
- **Mandatory safety check before every `PUT`:**
  - **Never** blindly run `GET -> append/modify -> PUT` without restoring the real secret values for every existing `isSecret: true` entry. Doing so will silently overwrite existing stack secrets with the literal string `"***"`.
  - Always resolve the real values of existing `isSecret: true` variables (for example from the vault) before constructing the `PUT` payload.
  - Assert programmatically or explicitly before sending `PUT` that **no** variable in the payload has `isSecret: true` with value `"***"`.

## Rollback

To roll back a deployment, revert or pin a known-good commit or image tag in Git, wait for CI and registry publication if applicable, and repeat the exact `sync` and `deploy` API sequence above.
