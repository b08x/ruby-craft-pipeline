---
name: tree-of-thoughts
description: Compare competing planning approaches or task breakdowns by pruning, expanding, and independently evaluating feasible alternatives.
---

# Tree of Thoughts (Planning Alternatives)

The orchestrator (Scrum Leader) runs this process whenever a choice materially changes the plan. `planner` explores and expands candidate branches; `devils-advocate` sets hard eligibility checks, prunes, and independently scores branches.

## Phases

1. **Frame the decision.** Give `planner` and `devils-advocate` the same brief, constraints, and open questions. Before reviewing proposals, `devils-advocate` sets hard eligibility checks (observable outcome, dependency order, stack/constraint compliance) and marks missing evidence as unknown.
2. **Explore.** Reuse the candidate shortlist (`C1..C6`) from `$HERMES_HOME/profiles/ruby-craft-profile/skills/brainstorm/SKILL.md` when supplied, preserving IDs, outcome, evidence, trade-offs, unknown/estimate, and likely failure mode. Fill specific coverage gaps only if a materially different viable strategy is missing.
3. **Prune.** `devils-advocate` classifies each branch by ID as `feasible`, `provisional`, or `excluded` with decisive evidence, retaining up to 3 materially different candidates.
4. **Expand.** `planner` develops each retained branch into ordered work slices, dependencies, design-pattern candidates (1–2 from `$HERMES_HOME/profiles/ruby-craft-profile/skills/ruby-design-patterns/SKILL.md`), acceptance checks, and assumptions.
5. **Evaluate.** `devils-advocate` scores each expanded branch on **goal coverage**, **feasibility**, and **verifiability** from `1` (unsupported) to `5` (directly supported), citing a fact or assumption per score. Excluded branches cannot win.
6. **Decide and hand off.** Select the winning branch (or synthesize compatible strengths on a tie while preserving source IDs). Have `planner` author the final `goals/<slug>/` package (`plan.md`, `facts-review.json`, `goal.md`, `tasks/`) and have `devils-advocate` perform final plan review.

Return a compact decision record containing criteria, branch IDs, dispositions, decisive evidence, selected strategy, and open conditions.
