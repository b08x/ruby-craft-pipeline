# ruby-craft-profile

Hermes Agent profile distribution (`v0.1.0`) configuring a four-teammate Ruby 3.x+ engineering roster via `hermes-teammates` and the Hermes Kanban board.

## Teammate Roster

- **`implementer`** — Builds scoped Ruby 3.x+ features, CLI/ROM/Dry components, and initial RSpec/Minitest/Cucumber tests.
- **`cleaner`** — Refactors passing code using Sandi Metz heuristics, OOD/TRUE principles, breadth-first stepdown ordering, and measured performance checks.
- **`hardener`** — Runs scoped Mutant mutation testing, adds missing tests, lints changed tests with StandardRB, and audits dependencies and `rom-sql` queries inside a read-only Bubblewrap (`bwrap`) production boundary (`scripts/hardener_handoff.py`).
- **`reviewer`** — Read-only gatekeeper auditing teammate JSON reports and issuing `APPROVE` or `REQUEST_CHANGES`.

Workflow: `implementer` → `cleaner` → `hardener` → `reviewer` (see [SOUL.md](SOUL.md) and [teammates.yaml](teammates.yaml)).

## Install, Setup & Verification

Run these steps once the repository is pushed and tagged (`git tag v0.1.0 && git push --tags`):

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

1. **Leak check:** Run `git ls-files` and confirm zero secrets (`.env`, `auth.json`), zero SQLite ledgers (`*.db*`, `plugin-data/`), and zero user directories (`memories/`, `sessions/`).
2. **Roster check:** Inside a fresh chat, run `/teammates` and confirm it loads `teammates.yaml` with `implementer`, `cleaner`, `hardener`, and `reviewer` and zero validation errors (a malformed `roster_file` fails softly to an empty roster).
3. **Kanban smoke test:** Ask the orchestrator to run a `teammate_chain` on a small Ruby class (e.g., adding a `Data.define` value object and its spec). Verify linked cards appear in the teammates lane, each stops in `Review` without auto-completing, and `kanban_complete` unlocks the next specialist.

## Development & Tests

Run the `hardener_handoff.py` acceptance test suite (Python `unittest`):

```sh
python3 -m unittest discover -s tests -v
```

See [CHANGELOG.md](CHANGELOG.md) for release history.
