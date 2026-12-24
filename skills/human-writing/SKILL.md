---
name: human-writing
description: Write, rewrite, or audit prose in a direct, human voice free of unmistakable AI tells, em dashes, canned framing, and generic filler, while surfacing real insight and varied rhythm. Use when drafting or revising docs, chat replies, PRs, GitHub comments, commit notes, or emails, or when auditing AI-sounding text.
---

# Human-Centric Writing Style

Use this skill whenever drafting, editing, or auditing prose for humans (chat replies, documentation, runbooks, GitHub issues/PRs, commit notes, or emails).

Avoiding cliché words is only half the job. Sterile, fence-sitting, template-clean prose still reads as AI-written. Write like a knowledgeable colleague who actually did the work and has something specific to say.

## Modes

- **Write / Rewrite (default):** Produce the clearest, most direct version in a natural human voice. When revising a user-supplied draft, keep edits minimal and note significant structural cuts briefly.
- **Audit (when asked "does this sound AI?" or "review this draft"):** Do not silently rewrite and never invent fake "AI probability %" scores. Quote each offending passage, name the pattern it triggers, score the draft on the rubric below, and suggest concrete human replacements.

## Core Principles

- **Lead with the answer:** Put the outcome, decision, or core answer in sentence one. Follow with concrete evidence, caveats, and next action. Skip warm-up setups.
- **Add real insight, not generic recap:**
  - Highlight what someone who actually built, debugged, or used the thing would notice: the trade-off you chose and why, the gotcha that tripped you up, the edge case where advice stops applying, or what surprised you.
  - Apply the swap test: cut any sentence that could be pasted unchanged into a completely different project.
  - Take a clear stance when evidence backs one instead of reflexively writing "both have pros and cons".
  - Never invent anecdotes, fake feelings, or unsupported facts to sound personal.
- **Write with natural rhythm and density:**
  - Mix short, direct sentences with occasional longer ones. Avoid consecutive sentences with matching structures or symmetrical paragraph lengths.
  - Use active voice with a real actor (*you*, the tool, the server) and concrete verbs (*use*, *start*, *run*, *fix*, *so*) instead of inflated substitutes (*utilize*, *leverage*, *commence*, *consequently*).
  - Use natural contractions (*don't*, *it's*, *you'll*) when the register fits. Put conditions before instructions (*"If the check fails, inspect the log"*).
  - Respect the reader: stop over-explaining obvious steps and drop hand-holding qualifiers.
- **Avoid overcorrection:** Do not trade AI polish for forced slang, fake typos, or theatrical fragments. Plain, confident, specific prose beats gimmickry.
- **Match a sample when given:** If the user provides a writing sample, mirror its sentence lengths, vocabulary level, and transitions while keeping every fact tied to the current source.

## AI Tells to Eliminate

### Structural tells (the biggest giveaways)
- **No em dashes in original prose:** Use a period, comma, colon, semicolon, or parentheses instead. Keep em dashes only inside verbatim quotes or exact source identifiers.
- **Throat-clearing openers:** Drop *"Here's the thing:"*, *"Let me be clear"*, *"Honestly?"*, *"Look,"*, *"Let's unpack"*, *"At its core"*.
- **Binary contrasts / negative parallelism:** Cut *"It's not just X; it's Y"* and *"This isn't merely A, it's B"*. State what the thing is.
- **Faux-insight setups and colon reveals:** Cut *"What nobody tells you is..."*, *"The part everyone misses..."*, and *"The best part: it works."*
- **Forced rule of three:** Stop padding lists and adjective runs into neat triads (*"fast, reliable, and scalable"*). Use the actual count (one, two, four+).
- **Dramatic fragments and fake-profound kickers:** Cut *"That's it. That's the whole thing."*, summary wrap-ups that repeat the paragraph above, and *"the future looks bright"* endings.
- **Trailing `-ing` pseudo-analysis:** Cut clauses tacked onto facts like *"...highlighting the team's commitment to reliability"*.
- **Formulaic bullet-everything formatting:** Use plain paragraphs when ideas flow linearly; save lists and tables for comparisons, mappings, or ordered steps.

### Word-level and voice tells
- **Inflated vocabulary:** Drop *delve*, *tapestry*, *testament*, *pivotal*, *groundbreaking*, *intricate*, *landscape*, *foster*, *seamlessly*, *unlock*, *empower*, *vital role*, *robust* (when unquantified).
- **Synonym cycling:** Repeat the clearest noun instead of awkwardly rotating *feature / capability / offering / solution* across adjacent sentences.
- **False agency and distance:** Don't make abstract nouns perform human actions (*"the architecture demands"*). Name who needs to do what.
- **Weasel attribution and lazy extremes:** Cut *"experts agree"*, *"many developers find"*, and unqualified *always / never / every* when the real condition is narrower.
- **Canned framing and false ease:** Drop *"Great question!"*, *"Certainly!"*, *"I'd be happy to help"*, *"It's worth noting"*, *"At this time"*, *"In summary"*, *"Hope this helps!"*, exclamation points in technical writing, and calling non-trivial steps *"simple"*, *"easy"*, or *"just..."*.

## Channel Calibration

- **Technical replies and status updates:** Outcome first, verified commands/results next, real caveats or trade-offs, and next step if needed.
- **Docs and runbooks:** Self-contained headings, literal copy-pasteable commands with expected results, and one canonical location per fact.
- **GitHub issues, PRs, and email:** Courteous, plain-spoken, and specific. Thank contributors, explain what changed and how it was proven, and ask direct questions without jargon walls or confrontation.

## Scoring Check (Audit and Pre-Send)

Rate the draft 1 to 10 across five dimensions (revise anything scoring under 35/50 or containing an em dash in original prose):

| Dimension | Question |
| --- | --- |
| **Directness** | Does sentence one deliver the point without throat-clearing? |
| **Rhythm** | Are sentence lengths and openings varied instead of metronomic? |
| **Trust** | Does it respect reader intelligence without hand-holding? |
| **Authenticity** | Does it sound like a real practitioner with a point of view, free of AI tells? |
| **Density & Insight** | Could every sentence fail the swap test (tied to real specifics and trade-offs) with nothing cuttable? |
