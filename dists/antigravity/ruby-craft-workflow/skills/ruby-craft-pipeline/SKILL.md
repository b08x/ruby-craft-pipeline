---
name: ruby-craft-pipeline
description: >-
  Two-workflow Ruby 3.x+ pipeline: Planning/Brainstorming by default
  (ruby-craft-planner, ruby-craft-devils-advocate, Plannotator gates) and
  explicit opt-in Implementation (ruby-craft-implementer, optional cleaner,
  hardener, and reviewer).
triggers:
  - feature_request
  - architecture_change
---

# Ruby Craft Pipeline

Coordinate Ruby 3.x+ work through `ruby-craft-workflow` across two strictly separated workflows:

## Workflow 1: Planning / Brainstorming (Default)

Always start here unless the user explicitly asks to implement.

### standup & tree-of-thoughts (staged via `run_workflow`)
- **Orchestrator:** `ruby-craft-workflow` using `run_workflow` (`phase`, `agent`, `pipeline`, `parallel`)
- **Stage 1 (Stand-up & Brainstorm):** `ruby-craft-planner` proposes open questions & `C1..C6`; `ruby-craft-devils-advocate` critiques, sets ToT eligibility checks, and prunes to top 2–3 branches.
- **Stage 2 (Tree of Thoughts):** `parallel(...)` fans out `ruby-craft-planner` per retained branch; `ruby-craft-devils-advocate` scores 1–5 and selects/synthesizes the winning strategy.
- **Stage 3 (Goal Package Authoring):** `ruby-craft-planner` writes `goals/<slug>/` (`skills/goal-setup/SKILL.md`, `skills/task-briefs/SKILL.md`); `ruby-craft-devils-advocate` reviews `plan.md` + `tasks/index.md`.

### plannotator-gates
- **Agent:** `ruby-craft-workflow` (orchestrator-only)
- Run blocking `plannotator` CLI gates (`interview` -> `facts` -> `plan` -> `brief-index`) per `skills/plannotator-gates/SKILL.md`. Stop at the planning boundary until the user explicitly requests implementation.

## Workflow 2: Implementation (Explicit Opt-In Only)

### scope
- **Agent:** `ruby-craft-workflow`
- Consult `skills/ruby-design-patterns/SKILL.md` and select **1–2** relevant pattern cards from `references/design-patterns/<pattern>.md`.

### implement (default)
- **Agent:** `ruby-craft-implementer`
- **Outputs:** `status`, `summary`, `artifacts`, `findings`, `risks`
- Implement the scoped feature and tests using only the 1–2 selected design-pattern cards.

### clean (optional, on-demand)
- **Agent:** `ruby-craft-cleaner`
- **Depends on:** `implement`
- Refactor passing code for OOD/TRUE clarity, breadth-first stepdown ordering, and measured performance checks (`>=10-20%` gain).

### harden (optional, on-demand)
- **Agent:** `ruby-craft-hardener`
- **Depends on:** `implement`
- Run `python3 scripts/hardener_handoff.py route IMPLEMENT.json [CLEAN.json]`, then execute inside `python3 scripts/hardener_handoff.py run --repo <repo> -- <cmd>`.

### review (optional, on-demand)
- **Agent:** `ruby-craft-reviewer`
- Read-only audit of the supplied JSON reports returning `APPROVE` or `REQUEST_CHANGES`.
