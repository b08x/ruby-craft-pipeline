---
name: brainstorm
description: Run an AgileBloom-style multi-perspective planning stand-up and turn an ambiguous request into focused questions, candidate approaches, and a planning brief.
---

# Brainstorm & Agile Stand-Up

The orchestrator acts as **Scrum Leader** and facilitates a structured, strictly planning-only stand-up between `planner` and `devils-advocate` before any code is written.

## Multi-Perspective Stand-Up Protocol

During the stand-up, capture perspectives across four lenses:
1. **Engineer** (`planner`): codebase reality, architecture, dependencies, and implementation feasibility.
2. **Linguist** (`devils-advocate`): pragmatic devil's advocate — domain naming, design-pattern fit (`$HERMES_HOME/profiles/ruby-craft-profile/skills/ruby-design-patterns/SKILL.md`), and hidden assumptions.
3. **Artist** (`devils-advocate`): ergonomics, user/CLI/API clarity, and structural simplicity.
4. **Scrum Leader** (orchestrator): backlog priority, scope boundaries, open-question capture, and synthesis.

## Workflow

1. **Extract intent & open questions.** Start from the user's request and any existing `goals/<slug>/` artifacts. Capture the intended outcome, constraints, success signal, and open questions needing user judgment (for `goals/<slug>/interview.json`).
2. **Surface candidate approaches.** When there is a real architectural or scope choice, have `planner` propose up to 6 candidate approaches (stable IDs `C1..C6`), each recording its outcome, evidence, trade-offs, unknown/estimate, and likely failure mode.
3. **Devil's-advocate critique.** Have `devils-advocate` challenge assumptions, surface risks, and highlight open questions that must be resolved.
4. **Hand off to Tree of Thoughts.** Pass the candidate shortlist and open questions forward to `$HERMES_HOME/profiles/ruby-craft-profile/skills/tree-of-thoughts/SKILL.md` for pruning, expansion, and scoring. For simple, unambiguous requests, `planner` may proceed directly to drafting `goals/<slug>/` without multi-branch expansion.
