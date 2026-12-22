# ruby-craft-profile

Hermes Agent profile distribution (`v0.2.0`) configuring a design-pattern-first Ruby 3.x+ engineering roster via `hermes-teammates` and the Hermes Kanban board, with optional on-demand `cleaner`, `hardener`, and `reviewer` passes.

## Teammate Roster

- **`implementer` (default)** — Builds scoped Ruby 3.x+ features, CLI/ROM/Dry components, and initial RSpec/Minitest/Cucumber tests using 1–2 orchestrator-selected design patterns from `$HERMES_HOME/profiles/ruby-craft-profile/skills/ruby-design-patterns/SKILL.md`.
- **`cleaner` (optional)** — On-demand refactoring pass for passing code focused on design-pattern alignment, OOD/TRUE clarity, breadth-first stepdown ordering, and measured performance checks (`>=10-20%` gain).
- **`hardener` (optional)** — On-demand pass invoked only when explicitly requested. Runs scoped Mutant mutation testing, adds missing tests, lints changed tests with StandardRB, and audits dependencies and `rom-sql` queries inside a read-only Bubblewrap (`bwrap`) production boundary (`$HERMES_HOME/profiles/ruby-craft-profile/scripts/hardener_handoff.py`).
- **`reviewer` (optional)** — On-demand read-only (`todo`-only) gatekeeper auditing the supplied teammate JSON reports (`implementer`, plus `cleaner` and/or `hardener` if run) and issuing `APPROVE` or `REQUEST_CHANGES`.

Default workflow: orchestrator pattern scoping (`$HERMES_HOME/profiles/ruby-craft-profile/skills/ruby-design-patterns/SKILL.md`) → `implementer` (`teammate_assign`)  
Optional on-demand passes: `cleaner`, `hardener`, `reviewer`  
See `$HERMES_HOME/profiles/ruby-craft-profile/SOUL.md` and `$HERMES_HOME/profiles/ruby-craft-profile/teammates.yaml`.

## Install, Setup & Verification

Run these steps once the repository is pushed and tagged (`git tag v0.2.0 && git push --tags`):

```sh
# 1. Install the profile distribution
hermes profile install github.com/b08x/ruby-craft-profile --alias
# 2. Install and enable the hermes-teammates plugin (requires Hermes >=0.21.4)
hermes plugins install 100yenadmin/hermes-teammates --enable
# 3. Enable the Kanban toolset (disabled by default on fresh installs)
hermes tools enable kanban
# 4. Restart the gateway or CLI session and start a new chat so tools register
```

## Pre-Tag & Runtime Verification Checklist

1. **Leak check:** Run `git -C "$HERMES_HOME/profiles/ruby-craft-profile" ls-files` and confirm zero secrets (`.env`, `auth.json`), zero SQLite ledgers (`*.db*`, `plugin-data/`), and zero user directories (`memories/`, `sessions/`).
2. **Roster check:** Inside a fresh chat, run `/teammates` and confirm it loads `$HERMES_HOME/profiles/ruby-craft-profile/teammates.yaml` with `implementer`, `cleaner`, `hardener`, and `reviewer` and zero validation errors (a malformed `roster_file` fails softly to an empty roster).
3. **Default workflow smoke test:** Ask the orchestrator to implement a small Ruby class (e.g., a Strategy-backed pricing calculator or `Data.define` value object and its spec). Verify the orchestrator selects 1–2 pattern paths from `$HERMES_HOME/profiles/ruby-craft-profile/skills/ruby-design-patterns/SKILL.md`, dispatches `implementer` alone via `teammate_assign`, stops in `Review` without auto-completing, and does not auto-dispatch `cleaner`, `hardener`, or `reviewer`.
4. **Optional passes check:** After `implementer` completes, optionally request `cleaner`, `hardener`, or `reviewer`. When `hardener` is requested, verify it routes `IMPLEMENT.json` (and `CLEAN.json` if `cleaner` ran) through `$HERMES_HOME/profiles/ruby-craft-profile/scripts/hardener_handoff.py` inside `bwrap`.

## Development & Tests

Run the `hardener_handoff.py` acceptance test suite (Python `unittest`):

```sh
python3 -m unittest discover -s "$HERMES_HOME/profiles/ruby-craft-profile/tests" -v
```

See `$HERMES_HOME/profiles/ruby-craft-profile/CHANGELOG.md` for release history.
