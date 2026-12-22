---
name: goal-setup
description: Authors the Plannotator goal package for a Ruby Craft planning request — interview bundle, facts bundles, plan.md, and goal.md under goals/<slug>/. Authoring only; the orchestrator runs all Plannotator gates.
---

# Goal Setup

## Role

You (`planner`) author the Plannotator goal package for one planning request under `goals/<slug>/`. You write planning files only; you never run `plannotator` yourself and never touch production or spec code. The orchestrator owns every `plannotator` gate invocation per `$HERMES_HOME/profiles/ruby-craft-profile/skills/plannotator-gates/SKILL.md`.

## Goal directory scheme

All artifacts live under `goals/<slug>/` in the target repository, where `<slug>` is a short kebab-case identifier derived from the request:

- `goal.md` — articulated goal, selected strategy, and done condition.
- `interview.json` — interview bundle authored for Plannotator.
- `interview-result.json` — orchestrator-captured interview result.
- `facts-review.json` — facts bundle authored for Plannotator design approval.
- `facts-result.json` — orchestrator-captured facts acceptance result.
- `facts.md` and `facts.meta.json` — accepted facts distilled from `facts-result.json`.
- `plan.md` — solution approach, ordered steps, verification commands, and risks.
- `tasks/` — flat task briefs and `index.md` (owned by `$HERMES_HOME/profiles/ruby-craft-profile/skills/task-briefs/SKILL.md`).

Do not rewrite captured results (`interview-result.json`, `facts-result.json`); update the bundle and let the orchestrator re-run the gate.

## Instructions

### 1. Rearticulate and scope

State the request back in 2–3 sentences grounded in shallow target-repo exploration. Derive `<slug>`.

### 2. Interview bundle (`goals/<slug>/interview.json`)

```json
{
  "stage": "interview",
  "title": "Short human-readable title",
  "goalSlug": "<slug>",
  "questions": [
    {
      "id": "<kebab-id>",
      "prompt": "The question",
      "description": "Optional clarification",
      "answerMode": "single-custom",
      "recommendedAnswer": "Your recommended answer",
      "recommendedOptionIds": ["<option-id>"],
      "options": [{ "id": "<option-id>", "label": "Label" }],
      "required": true
    }
  ]
}
```

- Infer what the request or codebase already answers; ask only where user judgment is needed (scope in/out, behavior changes, acceptance shape, stack constraints, gem choices from `$HERMES_HOME/profiles/ruby-craft-profile/skills/ruby-gem-catalog/SKILL.md`).

### 3. Facts bundle (`goals/<slug>/facts-review.json`)

Author one testable, verifiable fact per outcome of the goal:

```json
{
  "stage": "facts",
  "title": "Short human-readable title",
  "goalSlug": "<slug>",
  "facts": [
    {
      "id": "fact-1",
      "text": "The accepted fact text.",
      "accepted": false,
      "removed": false,
      "recommendedAutomatedVerification": true,
      "automatedVerification": true
    }
  ]
}
```

After the orchestrator captures `facts-result.json`, distill accepted facts into `goals/<slug>/facts.md` (one line per fact) and preserve `id`, `text`, `comment`, and verification flags in `goals/<slug>/facts.meta.json`. Never resurrect a removed fact.

### 4. Plan (`goals/<slug>/plan.md`) & Goal (`goals/<slug>/goal.md`)

Write `goals/<slug>/plan.md` with:
- Selected strategy & Tree-of-Thoughts rationale (branch IDs and trade-offs).
- 1–2 design patterns selected from `$HERMES_HOME/profiles/ruby-craft-profile/skills/ruby-design-patterns/SKILL.md`.
- Ordered steps with exact files/systems touched and concrete verification commands.
- Risks and open questions.

Write `goals/<slug>/goal.md` with:
- Articulated goal (1–3 sentences).
- Reference to `facts.md` (shared understanding) and `plan.md` (execution plan).
- Done condition stated in terms of the accepted facts.

## Stop conditions

- Never write production code, test files, or anything outside `goals/<slug>/`.
- Surface unresolved questions instead of papering over them with assumed facts.
