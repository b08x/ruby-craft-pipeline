# Facts

- SOUL.md defaults to running implementer alone via teammate_assign instead of automatically chaining implementer -> cleaner -> reviewer with teammate_chain.
- During task scoping, the orchestrator consults a compact pattern index, picks 1-2 relevant patterns, and passes only their exact $HERMES_HOME/profiles/ruby-craft-profile/references/Design_Patterns/ file paths in the implementer brief.
- A compact Ruby design pattern index maps problem forces to pattern names and exact references/Design_Patterns/*.md file paths so pattern selection never loads all 15 pattern files into context.
- implementer loads only the 1-2 pattern reference files specified in its task brief alongside skills/ruby/SKILL.md and skills/ruby-gem-catalog/SKILL.md, never bulk-reading references/Design_Patterns/.
- references/design_patterns_in_ruby/ stays in the repository as opt-in/manual reference only and is never referenced in SOUL.md, teammates.yaml, or default skill instructions.
- cleaner, hardener, and reviewer are all optional on-demand subagent tasks offered after implementer completes, never auto-dispatched.
- cleaner is lightened to focus on refactoring passing code for design-pattern alignment, OOD/TRUE clarity, and measured performance checks (>=10-20% gain) rather than strict Sandi Metz line/parameter-count gates.
- hardener and reviewer keep their strict gates when explicitly invoked: hardener enforces hardener_handoff.py route + bwrap write boundary + Mutant + standardrb + bundler-audit + rom-sql, and reviewer remains read-only (todo toolset) auditing only supplied reports.
- All profile paths remain anchored to $HERMES_HOME/profiles/ruby-craft-profile/, README.md reflects the optional-role workflow, and python3 -m unittest discover -s tests -v passes.
