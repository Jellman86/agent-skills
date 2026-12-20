---
name: prove-fix
description: Investigate root cause, reproduce failures before editing, and prove every bugfix or issue resolution with fresh before-and-after runtime evidence. Use when fixing any bug, resolving GitHub issues, verifying regressions, or before claiming any fix works.
---

# Prove Every Fix

Use this skill for any bugfix, regression fix, or issue resolution.

**Core rule:** No speculative fixes without root-cause evidence, and no "fixed" claims without fresh proof observed after the final edit.

## 1. Reproduce Before Editing

1. **Observe the actual failure first:** Run a reproduction on the unpatched code and record the concrete failure (failing CLI command, HTTP status/body, DB state, log error, rendered UI state, or a new regression test that genuinely fails before your change).
2. **Trace the real data/control path:** If the bug does not reproduce on the first attempt, inspect inputs, configuration, state, and logs across component boundaries rather than guessing at patches.
3. **Clarify ambiguity early:** If expected behavior or edge-case semantics are unclear, stop and ask the user before implementing a workaround.

## 2. Fix the Root Cause

- Make the smallest clean fix targeting the verified root cause.
- Never silence errors, bypass checks, or weaken/skip test assertions to force a green run.
- **Stop-and-reassess rule:** If 2 to 3 targeted fix attempts still fail reproduction, stop editing and re-examine your assumptions or architecture with the user instead of thrashing.

## 3. Prove the Fix Across the Real Boundary

Existing unit tests passing (or mocked tests that stub out the failing layer) do **not** prove a bug is fixed.

1. **Exercise the real broken boundary:**
   - Whenever possible, verify against the real execution path (real CLI invocation, real HTTP/API request, real database query/migration, real container/process, or real browser/DOM check) in addition to adding an automated regression test.
   - If using mocks is unavoidable for part of a suite, explicitly pair them with an unmocked end-to-end or integration check of the actual defect.
2. **Run the Fresh Verification Gate after your final edit:**
   - **Identify** the exact reproduction probe and regression checks that prove the fix.
   - **Run** them fresh **after** the last code edit (never cite stale output from before a refactor or cleanup).
   - **Inspect** full command output, exit codes, payloads, and logs to confirm zero errors and no skipped/relaxed assertions.
   - **Check edges:** Verify both the failing scenario (now passing) and adjacent cases/regressions.

## 4. Report Proof or Declare Blocked

- **For every fix, state:**
  1. **Before (reproduction):** exact command/input and observed failure.
  2. **Root cause & fix:** concise explanation of why it failed and what changed.
  3. **After (proof):** exact command/probe run after the final edit, observed passing output, and regression checks run.
- **Unprovable means Blocked:** If missing environment access, hardware, credentials, or external services prevent real verification, report exactly what was checked vs. what could not be verified, and do **not** claim the fix is proven.
