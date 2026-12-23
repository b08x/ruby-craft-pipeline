# Ruby Craft Workflow Rules

1. **Planning by Default & Strict Boundary:** Always start in the Planning / Brainstorming workflow (`ruby-craft-planner` + `ruby-craft-devils-advocate` + orchestrator `plannotator` CLI gates) unless the user explicitly asks to implement. `ruby-craft-planner` writes only under `goals/<slug>/`; `ruby-craft-devils-advocate` is strictly read-only.
2. **Optional Hardener & Cleaner Policy:** In the Implementation workflow, the default runs `ruby-craft-implementer` alone. Do **not** auto-dispatch `ruby-craft-cleaner`, `ruby-craft-hardener`, or `ruby-craft-reviewer` unless explicitly requested by the user.
3. **Design-Pattern Scoping:** Never bulk-load `references/design-patterns/`. Select 1–2 relevant `<pattern>.md` cards during task scoping and pass only those paths to `ruby-craft-implementer`.
4. **5-Field Report Contract:** Every specialist must end its response with the fenced JSON block defined in `references/subagent-report-contract.md` (`status`, `summary`, `artifacts`, `findings`, `risks`) using repo-relative POSIX paths.
5. **Hardener Write Boundary:** Before invoking `ruby-craft-hardener`, route `IMPLEMENT.json` (and `CLEAN.json` if run) via `python3 scripts/hardener_handoff.py route`, and execute all hardener commands inside `python3 scripts/hardener_handoff.py run --repo <repo> -- <cmd>` (Linux `bwrap`, fail-closed).
6. **Reviewer Isolation:** `ruby-craft-reviewer` and `ruby-craft-devils-advocate` are strictly read-only and must never edit files or execute terminal/web tools.
