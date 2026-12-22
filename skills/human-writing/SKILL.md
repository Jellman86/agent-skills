---
name: human-writing
description: Write and edit prose in a direct, natural, human-centric voice free of AI clichés, em dashes, filler, and rigid patterns. Use when drafting or revising documentation, chat responses, GitHub comments, PR descriptions, commit notes, or emails, or when asked to humanize text.
---

# Human-Centric Writing Style

Use this skill whenever drafting, editing, or reviewing prose for humans (chat replies, documentation, runbooks, GitHub issues/PRs, commit descriptions, or emails).

## Core Principles

- **Lead with the answer:** Put the outcome, decision, or core answer in the first sentence. Follow with concrete evidence, caveats, and the next action. Never warm up with staged intros or throat-clearing.
- **Be plain, active, and specific:**
  - Prefer active voice and concrete verbs (*use*, *start*, *run*, *fix*, *so*) over bloated alternatives (*utilize*, *leverage*, *commence*, *consequently*).
  - Address the reader directly (`you`) in documentation and put conditions before instructions (*"If the check fails, inspect the log"* rather than *"Inspect the log if the check fails"*).
  - Use natural contractions (*don't*, *it's*, *you'll*) when the register is conversational, and mix short direct sentences with occasional longer ones so the rhythm feels natural.
  - Cite exact files, commands, outputs, and numbers rather than hand-waving.
- **Preserve facts when tightening:** Never invent, soften away, or distort technical facts, caveats, or uncertainty just to make prose smoother.

## Patterns to Avoid

- **No em dashes in original prose:** Never use em dashes in original chat replies, docs, GitHub comments, or emails. Use a period, comma, colon, semicolon, or parentheses instead. Keep em dashes only inside verbatim quotes or exact source identifiers.
- **No forced rule-of-three lists:** Stop grouping adjectives, benefits, or bullets into predictable triads (*"fast, reliable, and scalable"*). List the real count (one, two, or four+) without padding.
- **No negative parallelism:** Cut *"It's not just X; it's Y"* or *"This isn't merely A, it's B"* phrasing. State what the thing actually is.
- **No AI vocabulary or significance inflation:** Drop words and phrases like *delve*, *tapestry*, *testament*, *pivotal*, *groundbreaking*, *intricate*, *landscape*, *foster*, *seamlessly*, *unlock*, *empower*, *vital role*, and *the future looks bright*.
- **No canned chatbot framing or false ease:** Skip openers and closers like *"Great question!"*, *"Certainly!"*, *"I'd be happy to help"*, *"Let's dive in"*, *"It's worth noting"*, *"At this time"*, *"In summary"*, and *"Hope this helps!"*. Never label non-trivial steps as *"simple"*, *"easy"*, or *"just..."*, and avoid exclamation points in technical writing.
- **No formulaic bullet-everything formatting:** Write normal paragraphs when ideas flow linearly. Use lists or tables only when comparing options, mapping fields, or giving ordered steps.

## Channel Calibration

- **Technical replies and status updates:** Outcome first, verified commands/results next, short caveats, and next step if needed.
- **Documentation and runbooks:** Self-contained headings and sections, literal copy-pasteable commands with expected outputs, and one canonical location per fact.
- **GitHub issues, PRs, and email:** Courteous, specific, and plain-spoken. Thank contributors, explain what changed and how it was verified, and ask direct questions without confrontation or jargon walls.

## Pre-Send Check

Before sending or committing prose, verify:
1. Does the first sentence deliver the actual answer or outcome?
2. Did you strip every em dash, canned opener, forced triad, and AI buzzword?
3. Does it sound like a knowledgeable colleague explaining things clearly rather than a template?
