---
name: scoped-review
description: Decompose broad review, audit, or improvement requests (UI, performance, architecture, game development, codebase quality) into focused per-module or per-aspect subagent investigations followed by an overarching synthesis pass. Use when asked to broadly improve, review, or audit an app, UI, performance, or game.
---

# Scoped Multi-Aspect Review and Improvement

Use this skill for broad, multi-part requests such as *"improve the UI"*, *"review performance"*, *"improve the game"*, *"audit this codebase"*, or *"find what needs fixing"*.

Do not run one shallow, repo-wide pass that returns generic checklist advice. Split the work into concrete slices, investigate each slice deeply on its own (via focused subagents whenever available), and save the overarching pass for the end.

For narrow, single-bug tasks, skip this workflow and go straight to `prove-fix`.

## 1. Map Real Slices First

1. Do a fast, shallow inventory of the actual project structure to identify real modules, screens, subsystems, or disciplines. Skip slices that do not exist.
2. Slice along natural boundaries:
   - **Performance review:** one slice per hot path or module (for example DB queries, API endpoints, background jobs, rendering/frame loop, caching/memory, bundle size).
   - **UI and UX improvement:** one slice per screen/area or distinct concern (for example navigation and layout, core workflows/forms, visual hierarchy and template tropes, loading/empty/error states, responsiveness and accessibility).
   - **Game development:** one slice per subsystem or discipline (for example controls and game feel, core loop and pacing, level design, HUD/UI, audio, frame-time/performance).
   - **Codebase or architecture audit:** one slice per package, service, or layer (plus a security/config slice when relevant).
3. **Bound the scope:** If there are more meaningful slices than you can inspect deeply in one round, list the candidate slices and ask the user which ones to prioritize instead of spreading thin.

## 2. Investigate One Slice at a Time (Subagent Per Slice)

1. **Delegate narrowly:** Spawn one focused subagent per slice using the harness's delegation tool (follow `agent-delegation` for primitive selection, zero-history briefs, and avoiding model overfitting). If subagents are unavailable or slices share runtime state, work through the slices **sequentially**, finishing one slice's notes before starting the next.
2. **Default to read-only investigation:** Gather verified findings before making sweeping edits. When authorized to edit in parallel across slices, enforce strictly disjoint file ownership or isolated git worktrees so subagents never overwrite each other.
3. **Require a sharp brief for every subagent:**
   - **Exact scope:** the specific directories, files, routes, screens, or discipline owned, plus what is explicitly out of scope.
   - **Evidence bar:** exact `file:line` references, measured timings/profiler output, real runtime/UI observations, or reproducible defect steps. Ban generic textbook advice untied to this codebase.
   - **Compact return format:** top findings ranked by user impact, concrete recommended change, trade-offs or risks, and anything blocked or unverified.

## 3. Run the Overarching Pass Last

Only **after** every slice reports back, perform the coordinator's overarching synthesis pass:

1. **Deduplicate and filter:** Merge duplicate findings and drop any vague or unsupported claims.
2. **Catch cross-slice interactions:** Look specifically for problems single-slice reviewers miss (for example an API payload shape causing UI jank, physics and audio spikes colliding inside one frame budget, or duplicated logic across two modules).
3. **Rank and align:** Order the final plan by real user impact versus effort and risk. Ask the user before making large architectural, visual, or breaking trade-offs.
4. **Verify fixes:** When implementing approved changes, follow `prove-fix` for each fix so every improvement is backed by fresh before-and-after evidence (benchmarks, frame timings, HTTP/DB checks, or rendered UI checks).

## Anti-Patterns

- Giving one agent or subagent the whole app with *"tell me how to improve everything"*.
- Spawning subagents with overlapping areas or editing the same files concurrently.
- Reporting long checklists of hypothetical improvements without pointing to actual code, metrics, or observed behavior in the project.
