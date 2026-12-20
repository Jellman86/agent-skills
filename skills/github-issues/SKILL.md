---
name: github-issues
description: Fetch, triage, clarify, and optionally resolve upstream GitHub issues for a repository using gh CLI or the GitHub API. Use when pulling all open issues, triaging an issue backlog, checking upstream bug reports, or fixing multiple GitHub issues end-to-end with verified proof.
---

# GitHub Issues Workflow

Use this skill whenever fetching, triaging, or fixing upstream GitHub issues for a repository.

## 1. Fetch All Upstream Issues Completely

1. **Resolve the target repository (`<owner>/<repo>`):**
   - Check `git remote -v`. If working in a fork with an `upstream` remote, target `upstream` unless the user specifies `origin` or another repo slug.
2. **Avoid silent pagination truncation:**
   - `gh issue list` defaults to 30 items. Always raise `--limit` or paginate via `gh api`:
     - `gh issue list -R <owner>/<repo> --state open --limit 1000 --json number,title,labels,state,url,updatedAt,comments`
     - Or `gh api --paginate "repos/<owner>/<repo>/issues?state=open&per_page=100"` (remember GitHub's REST `/issues` endpoint includes pull requests, so filter out items with a `pull_request` field).
3. **Read full context for candidate issues:**
   - Inspect issue bodies and full comment threads: `gh issue view <number> -R <owner>/<repo> --comments`.
   - Check linked or open pull requests (`gh pr list -R <owner>/<repo> --search "<number>"` or GraphQL `timelineItems` / `closedByPullRequestsReferences`) so you do not duplicate an in-flight fix or miss maintainer decisions in comments.

## 2. Triage and Clarify Before Editing

1. **Check each issue against the current codebase:**
   - Classify every issue as **Reproducible**, **Already fixed / Stale**, **Ambiguous (needs decision)**, or **Blocked (missing environment/repro info)**.
2. **Present a concise triage table** listing issue `#`, title, classification, linked PRs, and suspected root cause or blocker.
3. **Ask questions where needed before coding:**
   - Whenever an issue has ambiguous expected behavior, UX/API breaking trade-offs, missing reproduction steps, or competing priorities, stop and ask the user concise clarifying questions rather than guessing.

## 3. Optional Mode: Fix All Issues (with Mandatory Proof)

Run this phase when the user asks to fix the issues (or approves fixes after triage):

1. **Load and enforce `prove-fix` for every single issue:**
   - Work through actionable issues one by one (or in clean per-issue commits/branches).
   - **Reproduce before fixing:** Observe the failure on unpatched code first.
   - **Fix the root cause:** Make minimal, clean root-cause changes without masking symptoms or relaxing assertions.
   - **Prove the fix after the final edit:** Exercise the real broken boundary (real runtime/CLI/HTTP/DB/UI check, not mock-only unit tests alone) and run regression checks.
   - **Never guess when blocked:** If an issue cannot be reproduced or verified locally, or still needs a user decision, leave it unpatched (or clearly marked **Unverified / Blocked**) and ask the user.
2. **Report per-issue proof clearly:**
   - Summarize every fetched issue by number (`Fixed & Proven`, `Already Fixed`, `Needs User Decision`, or `Blocked`) and include the exact before/after reproduction commands and observed outputs for every fix.
