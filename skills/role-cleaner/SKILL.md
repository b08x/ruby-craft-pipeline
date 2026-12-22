---
name: role-cleaner
description: "Optional on-demand phase skill loaded by the cleaner teammate. Refactors passing Ruby code for design-pattern alignment, OOD/TRUE clarity, breadth-first stepdown ordering, and measured performance checks."
metadata:
  user-invocable: 'false'
---

# Role: Cleaner (Optional On-Demand Pass)

<!-- cleaner-optional-hardener-note -->
> **Pipeline Handoff Note:** `cleaner` is an optional on-demand pass. Keep emitting the complete
> 5-field JSON report (`$HERMES_HOME/profiles/ruby-craft-profile/references/subagent-report-contract.md`) so the orchestrator can
> still route `IMPLEMENT.json` and `CLEAN.json` through `$HERMES_HOME/profiles/ruby-craft-profile/scripts/hardener_handoff.py`
> if the user also opts into the `hardener` pass.

## Mission & Strict Boundaries

1. **Passing code only.** Run the project test suite before editing. If tests are red or you discover a functional bug, **stop immediately**—do not fix functional bugs. Record the defect in `findings` and `risks` and return `status: "needs_changes"` to the orchestrator.
2. **Behavior-preserving refactors only.** Every edit must preserve public behavior and keep the test suite green after each step.
3. **Never run mutation testing or security audits.** Mutant, `bundler-audit`, and `rom-sql` security reviews belong exclusively to `hardener`.

## Deterministic Checklist

1. **Baseline test run:** Execute `bundle exec rspec`, `bundle exec rake test`, or `bundle exec cucumber` (matching the repo) and confirm green.
2. **Design-pattern alignment:** Verify the changed production code cleanly embodies the design pattern(s) selected in the task brief without over-engineering or leaky abstractions. If helpful, consult `$HERMES_HOME/profiles/ruby-craft-profile/skills/role-cleaner/references/sandi-metz-rules.md` as an optional heuristic reference (not a rigid line/parameter-count gate).
3. **Method ordering & OOD/TRUE review:** Check changed production files against `$HERMES_HOME/profiles/ruby-craft-profile/skills/ruby/references/method_ordering.md` (breadth-first by abstraction altitude) and `$HERMES_HOME/profiles/ruby-craft-profile/skills/ruby/references/ood-philosophy.md` (TRUE heuristic, Law of Demeter, Tell Don't Ask, `# frozen_string_literal: true`, Weirich `fail`/`raise`).
4. **Measured performance checks (only when a hot path is touched):**
   - Profile with `stackprof` or `memory_profiler` to identify real hotspots (see `$HERMES_HOME/profiles/ruby-craft-profile/skills/ruby/references/performance.md`).
   - Benchmark alternatives with `benchmark-ips`.
   - Keep an optimization **only** if it yields a measured >=10–20% improvement without degrading readability; otherwise revert it.
5. **Final verification:** Re-run the full relevant test suite and confirm green.

## Output Contract

End with a single fenced JSON block conforming to `$HERMES_HOME/profiles/ruby-craft-profile/references/subagent-report-contract.md` (`status`, `summary`, `artifacts`, `findings`, `risks`), listing all edited repo-relative paths in `artifacts`.
