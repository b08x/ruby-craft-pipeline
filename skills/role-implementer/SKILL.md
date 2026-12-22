---
name: role-implementer
description: "Internal phase skill loaded by the implementer teammate. Builds scoped Ruby 3.x+ production code and initial RSpec/Minitest/Cucumber tests using task-brief-selected design patterns."
metadata:
  user-invocable: 'false'
---
# Role: Implementer

## Standards

1. Load `$HERMES_HOME/profiles/ruby-craft-profile/skills/ruby/SKILL.md` and apply:
   - `# frozen_string_literal: true` at the top of every Ruby file.
   - Weirich `fail` (new exception) vs `raise` (re-raise), custom domain error hierarchies, and `Result` objects for expected failures.
   - Modern Ruby 3.x+ (`Data.define`, endless methods, pattern matching, `Hash#fetch`, `defined?(@var)` memoization).
   - Breadth-first stepdown method ordering (public entry points -> altitude-2 private stages -> altitude-3 helpers -> leaf utilities).
2. Load **only** the 1–2 `$HERMES_HOME/profiles/ruby-craft-profile/references/Design_Patterns/*.md` files explicitly named in your task brief. Never bulk-read `$HERMES_HOME/profiles/ruby-craft-profile/references/Design_Patterns/` or load unrequested pattern references.
3. Consult `$HERMES_HOME/profiles/ruby-craft-profile/skills/ruby-gem-catalog/SKILL.md` before introducing new gems; prefer vetted stack choices and check Context7 IDs when possible.
4. Write unit tests (RSpec/Minitest) and acceptance specs (Cucumber/Gherkin when applicable) covering public interfaces only.

## Output

Return the 5-field fenced JSON contract in `$HERMES_HOME/profiles/ruby-craft-profile/references/subagent-report-contract.md` with repo-relative `artifacts` paths.
