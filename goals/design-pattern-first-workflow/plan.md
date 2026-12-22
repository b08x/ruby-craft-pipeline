# Plan: Design-Pattern-First Ruby Craft Workflow

## Solution Approach

Refactor `ruby-craft-profile` from a mandatory `implementer -> cleaner -> reviewer` chain into a **design-pattern-first, single-phase default workflow**:

1. **Compact Pattern Index (`skills/ruby-design-patterns/SKILL.md`):** Create a lightweight decision-matrix skill mapping common Ruby design forces (e.g., varying algorithms -> Strategy, incompatible interfaces -> Adapter, multi-step construction -> Builder, undoable actions -> Command, cross-cutting behavior -> Decorator, event broadcast -> Observer, etc.) to exact `$HERMES_HOME/profiles/ruby-craft-profile/references/Design_Patterns/<file>.md` paths. Neither the orchestrator nor `implementer` ever bulk-reads all 15 pattern files or `references/design_patterns_in_ruby/`.
2. **Orchestrator-Led Pattern Scoping (`SOUL.md`):** During task scoping, the orchestrator consults `skills/ruby-design-patterns/SKILL.md`, picks 1–2 relevant patterns, and passes only those exact file paths in the `implementer` brief via `teammate_assign`. At completion, the orchestrator presents the result and offers `cleaner`, `hardener`, and `reviewer` as optional on-demand tasks—never auto-dispatching them.
3. **Pattern-Focused Implementer & Lightened Cleaner (`teammates.yaml`, `skills/role-implementer/SKILL.md`, `skills/role-cleaner/SKILL.md`):** `implementer` loads only the 1–2 pattern files named in its brief alongside `skills/ruby/SKILL.md` and `skills/ruby-gem-catalog/SKILL.md`. `cleaner` shifts from strict Sandi Metz line/parameter-count gates to pattern alignment, OOD/TRUE clarity, and measured performance checks (`>=10-20%` gain). `hardener` (`hardener_handoff.py route` + Linux `bwrap` + Mutant + `standardrb --no-fix` + `bundler-audit` + `rom-sql`) and `reviewer` (read-only `todo` toolset auditing only supplied reports) keep their strict gates when explicitly invoked.

## Ordered Steps

### 1. Create Compact Pattern Index Skill
- **Files:** `skills/ruby-design-patterns/SKILL.md` (new)
- **Changes:** Add a concise Ruby design-pattern selection table covering all 15 files in `references/Design_Patterns/` with: problem/force, pattern name, and exact `$HERMES_HOME/profiles/ruby-craft-profile/references/Design_Patterns/<File>.md` path. Include an explicit rule against bulk-loading `references/Design_Patterns/` or referencing `references/design_patterns_in_ruby/`.
- **Verification:**
  - Verify every path in `skills/ruby-design-patterns/SKILL.md` corresponds to an existing file in `references/Design_Patterns/`.
  - `rg -n "design_patterns_in_ruby" skills/ruby-design-patterns/SKILL.md` returns 0 matches.

### 2. Refactor Orchestrator Rules (`SOUL.md`)
- **Files:** `SOUL.md`
- **Changes:**
  - Replace the mandatory `teammate_chain` (`implementer -> cleaner -> reviewer`) default with single-phase `teammate_assign(teammate="implementer", ...)` after consulting `skills/ruby-design-patterns/SKILL.md` and embedding 1–2 exact pattern file paths in the brief.
  - Make `cleaner`, `hardener`, and `reviewer` all optional on-demand tasks offered after `implementer` finishes (or invoked when explicitly requested by the user).
  - Preserve Kanban review inspection (`kanban_complete`, `teammate_request_changes`, `source_run_ids`, `teammate_check`), optional `hardener` `hardener_handoff.py route` + `bwrap` write-boundary rules, and `reviewer` approval rules when those optional roles are invoked.
  - Note that `hardener_handoff.py route` works with `IMPLEMENT.json` alone (or `IMPLEMENT.json` + `CLEAN.json` when `cleaner` was run).
- **Verification:**
  - `rg -n "teammate_chain" SOUL.md` confirms it is not the default workflow.
  - `rg -n "design_patterns_in_ruby" SOUL.md` returns 0 matches.

### 3. Update Teammate Roster & Role Skills
- **Files:** `teammates.yaml`, `skills/role-implementer/SKILL.md`, `skills/role-cleaner/SKILL.md`
- **Changes:**
  - `teammates.yaml` & `skills/role-implementer/SKILL.md`: Instruct `implementer` to load only the 1–2 pattern files named in its task brief alongside `skills/ruby/SKILL.md` and `skills/ruby-gem-catalog/SKILL.md`, never bulk-reading `references/Design_Patterns/`.
  - `teammates.yaml` & `skills/role-cleaner/SKILL.md`: Mark `cleaner` as an optional on-demand pass; replace strict Sandi Metz / RuboCop Metrics line-and-argument-count gating with refactoring passing code for design-pattern alignment, OOD/TRUE clarity, breadth-first method ordering, and measured performance checks (`>=10-20%` gain). Keep `sandi-metz-rules.md` as optional reference only.
  - `teammates.yaml`: Update `reviewer` description/instructions to reflect that `cleaner` and `hardener` are both optional—`reviewer` audits only the reports actually supplied (`implementer`, and `cleaner`/`hardener` if run).
  - Keep `hardener` strict (`hardener_handoff.py` + `bwrap` + Mutant + `standardrb --no-fix` + `bundler-audit` + `rom-sql`) when explicitly invoked.
- **Verification:**
  - `rg -n "design_patterns_in_ruby" teammates.yaml skills/` returns 0 matches.
  - Verify all `$HERMES_HOME/profiles/ruby-craft-profile/` paths in `teammates.yaml` and `skills/` resolve to existing repo files.

### 4. Update Documentation & Run Tests
- **Files:** `README.md`, `distribution.yaml` (check version/description if needed)
- **Changes:**
  - Update `README.md` roster, default workflow (`implementer` with orchestrator-selected design patterns; `cleaner`, `hardener`, and `reviewer` all optional), and pre-tag verification checklist.
- **Verification:**
  - `python3 -m unittest discover -s tests -v` passes all tests.
  - `git status` and `rg` check confirm zero references to `design_patterns_in_ruby` in `SOUL.md`, `teammates.yaml`, `skills/`, or `README.md`.

## Risks & Open Questions

- **Optional Cleaner + Hardener Handoff:** `scripts/hardener_handoff.py route` accepts one or more report JSON files (`IMPLEMENT.json` alone, or `IMPLEMENT.json CLEAN.json`). We will verify in `tests/test_hardener_handoff.py` or CLI usage that single-report routing works cleanly when `cleaner` is skipped.
- **Profile Path Anchoring:** All paths in `SOUL.md`, `teammates.yaml`, `README.md`, and `skills/` must stay anchored to `$HERMES_HOME/profiles/ruby-craft-profile/`.
