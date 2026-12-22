# Goal: Design-Pattern-First Ruby Craft Workflow

Refactor the `ruby-craft-profile` workflow so that the orchestrator selects 1–2 relevant Ruby design patterns upfront via a compact pattern index and passes only those exact reference paths to `implementer`, avoiding context-window bloat. Make `cleaner` (lightened to focus on pattern alignment, OOD/TRUE clarity, and measured performance), `hardener` (strict Mutant + `bwrap` write boundary), and `reviewer` (read-only) all optional, on-demand subagent tasks rather than a mandatory post-implementation chain.

- **Shared Understanding:** [facts.md](facts.md)
- **Execution Plan:** [plan.md](plan.md)

## Done Condition

All facts in [facts.md](facts.md) are satisfied, every step in [plan.md](plan.md) is implemented and verified, and `python3 -m unittest discover -s tests -v` passes with all profile paths anchored to `$HERMES_HOME/profiles/ruby-craft-profile/`.
