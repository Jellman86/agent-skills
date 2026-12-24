---
name: agent-delegation
description: Delegate tasks, request cross-model second opinions, hand off work, or coordinate with other agents and threads (especially via T3 Code orchestration). Use when consulting a different model family, running background or isolated worktree tasks, continuing another thread, or handing off across machines.
---

# Agent Delegation and Cross-Model Coordination

Use this skill whenever bringing another agent or model into the task: delegating bounded work, asking for an independent second opinion, continuing an existing thread, or handing work across worktrees or machines.

Pair this skill with `scoped-review` when decomposing a broad request (such as UI, performance, or game audits) into slices; `scoped-review` decides *how to split the work*, and this skill governs *how to communicate with the other agents*.

## 1. Decide Whether to Delegate

Multi-agent calls carry real coordination and token overhead (often several times a single agent). Delegate only when at least one of these applies:

- **Context isolation:** Heavy reading, logs, or exploration would crowd out the parent context.
- **Parallelism:** Independent tasks or worktrees can move concurrently without touching the same files.
- **Genuine perspective or skill diversity:** A different model family, reasoning profile, or specialized reviewer adds signal you would otherwise miss.

For small, local changes you can finish and verify directly, do them yourself.

## 2. Pick the Right Primitive

| Goal | T3 Code primitive |
| --- | --- |
| Quick scoped task on the same provider and inherited settings | Native subagent |
| Different provider or model, custom options, background run, isolated checkout (`worktree`), or linked machine | `delegate_task` (call `orchestrator_capabilities` once first) |
| Ongoing conversation with a named thread or continuing an existing reviewer | `t3_thread_send` (`t3_thread_read` first when given a thread ID) |
| Moving *this* thread and its uncommitted edits to another worktree or machine | `t3_worktree_handoff` / `t3_thread_handoff` |
| Separate top-level thread explicitly requested by the user | `t3_thread_launch` |
| Standalone terminal with no orchestrator MCP available | Read-only headless CLI review (`claude -p --permission-mode plan`, `codex exec -s read-only`, `gemini -p --approval-mode plan`) |

Inside T3 Code, never fall back to headless CLI pipes when a provider or model is unavailable; report it instead.

## 3. Avoid Overfitting to One Model or Approach

When you delegate to a wildly different model, you are hiring it for its own strengths and blind-spot coverage. Over-prescribing destroys the exact value of delegating.

- **Discover capabilities at runtime:** Query live providers, models, and options (via `orchestrator_capabilities` in T3 Code) instead of hardcoding model names, vendor stereotypes, or brittle recipes.
- **Specify the outcome and constraints, not your method:** State what must be true and what constraints apply. Avoid scripting the delegate's reasoning steps, feeding it your preferred hypothesis, or prescribing line-by-line edits unless a hard contract requires it.
- **Do not anchor reviewers:** On reviews and second opinions, pass the artifact and goals without your reasoning chain, confidence level, or leading prompts (*"confirm this is safe"*). Let the other model inspect independently.
- **Adapt to the role, not the brand:**
  - *Research / scouting:* bounded question, scope, and citation/evidence bar.
  - *Review / second opinion:* artifact, real invariants/goals, severity + evidence output, no reasoning leakage.
  - *Implementation:* goal, acceptance proof, scope/worktree boundary, and repo conventions (not pseudocode).
  - *Prose / writing:* audience, verified facts, constraints, and desired voice (point to `human-writing` when relevant) without pre-writing the draft.
- **Keep briefs portable:** Avoid rigid boilerplate or harness-specific habits that choke smaller models or straitjacket stronger ones.

## 4. Write a Zero-History Brief

A delegated agent starts with only your `task` (no parent conversation history). Include these five essentials and nothing superfluous:

1. **Objective and boundary:** One clear goal and what is explicitly out of scope.
2. **Concrete artifact:** Commit SHA, exact `file:line` pointers, or a full `git diff --binary` patch (including relevant new files and uncommitted edits) when the reviewer is in a separate worktree or remote machine.
3. **Authority and safety:** Read-only vs. disjoint edits vs. isolated worktree. Keep child permissions within parent bounds (monotonic narrowing), forbid sub-delegating unless requested, and **never put secrets in `task`**.
4. **Return shape:** The exact compact output you need back (for example ranked findings with `file:line`, severity, and evidence; or PR URL, head SHA, and checks/reviews state).
5. **Stop condition:** When to halt and escalate instead of guessing.

## 5. Follow-Ups, Verification, and Guardrails

- **Re-checks vs. ongoing threads:** For review re-checks, default to a fresh `delegate_task` with the original brief, prior findings, and objections so the re-check is unbiased. Reuse an existing delegate thread via `t3_thread_send` when the user wants continued conversation with that reviewer.
- **Verify delegated claims:** Treat another agent's conclusions as hypotheses until checked against actual code or runtime evidence (`prove-fix`). Never rubber-stamp a review or claim a delegated change works without proof.
- **Cap back-and-forth:** Stop ping-ponging after a review and one targeted re-check. Escalate genuine design disagreements to the user.
- **T3 Code lifecycle hygiene:** Follow a running delegate's wakeup rather than polling (`task_status`, `sleep`, watchers). Stop unneeded child tasks with `task_cancel`, never `t3_thread_interrupt`. When citing threads in replies, use each thread's `link` verbatim.
