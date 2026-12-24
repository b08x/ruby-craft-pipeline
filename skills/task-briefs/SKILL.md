---
name: task-briefs
description: Authors flat task briefs and the dependency-ordered index under goals/<slug>/tasks/. Status lives in frontmatter; the orchestrator flips it. Authoring only; never gates its own work.
---

# Task Briefs

## Role

You (`planner`) distill planned work into small, single-outcome task briefs written as flat files under `goals/<slug>/tasks/`. You author files only and never change `status` values; only the orchestrator advances task status after Plannotator gate approval.

## File layout

- `goals/<slug>/tasks/index.md` — dependency-ordered index of all briefs with acceptance coverage (target of the Plannotator `brief-index` gate).
- `goals/<slug>/tasks/NNN-<short-name>.<type>.md` — one brief per file, where `NNN` is a stable two- or three-digit sequence number, `<short-name>` is a lowercase hyphenated short title (3–5 words), and `<type>` is `feature|bug|refactor|test|docs|chore|ci`.
- **Split briefs (`NNNb` / `NNNc`):** When a brief is blocked mid-flight by a dependency or scope boundary, split the remainder into a sibling brief suffixed `b`, `c`, etc., and cross-note both briefs and `index.md`.
- **Repair briefs (`NNNr`):** When regression checks uncover a pre-existing or test-infrastructure defect blocking later briefs, insert a bounded repair brief suffixed `r` (e.g., `02r-fix-tui-config-clobber.bug.md`) before resuming dependent briefs.

## Brief format

```markdown
---
id: NNN-short-name-type
title: <ACTION-ORIENTED TITLE>
type: feature
status: draft
depends_on: []
---

## Outcome
One observable behavior or independently checkable prerequisite, mapped to parent acceptance criteria (`goals/<slug>/facts.md` fact IDs).

## Design patterns
1–2 pattern cards from `$HERMES_HOME/profiles/ruby-craft-profile/skills/ruby-design-patterns/SKILL.md` applicable to this brief.

## Allowed paths
Exact production, spec, and supporting file paths (no wildcards). Default maximum: 3 production files, 2 spec files, 2 supporting files.

## Inputs and exclusions
Required input contracts, vetted gem evidence, and explicit exclusions.

## Checks
Failing focused test to add (or existing check), exact check commands with expected results, and regression checks.

## Stop condition
Missing dependency, unclear contract, scope growth, or unrunnable checks returns control to the orchestrator.
```

- `status` starts at `draft`; only the orchestrator advances it (`draft` -> `ready` -> `in_progress` -> `done`).
- `depends_on` lists prerequisite brief IDs.

## Index format

`index.md` lists every brief in dependency order with its `id`, `title`, allowed paths summary, covered `facts.md` IDs, and current `status`. Every accepted fact maps to at least one brief.

Include these sections whenever applicable:

- **Recorded budget exceptions:** list any brief exceeding the default `3 prod / 2 spec / 2 supporting` budget, its authorization status (pending vs. `AUTHORIZED`), rationale (e.g., pure `git mv`/`git rm`), and a fallback split plan.
- **Deletion & graph coverage prerequisite:** before dispatching any brief that deletes classes, modules, or files, record that the orchestrator must run `check_index_coverage` (via `codebase-memory-mcp`) over the candidate paths and consumers (or note manual source census if unindexed).
- **Superseded briefs:** when a mid-flight rethink replaces pending briefs, keep pointers mapping each superseded brief to its replacement and mark it `do not dispatch`.

## Rules

1. Verify ID and filename uniqueness against existing briefs in `tasks/`.
2. Split independent behaviors even when they fit one file budget.
3. Write no production code, no unit tests, and nothing outside `goals/<slug>/tasks/`.
