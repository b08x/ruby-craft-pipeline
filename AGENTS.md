# AGENTS.md — ruby-craft-profile

This repository is **not application source code**. It is a Hermes agent profile
distribution (`ruby-craft-profile` v0.1.0) that configures a four-teammate Ruby
engineering roster (`implementer`, `cleaner`, `hardener`, `reviewer`) via the
`hermes-teammates` plugin and the Hermes Kanban board. Agents working in this
repo are editing profile configuration, skills, references, and the Python
hardener-handoff tool — not a Ruby application.

## Directory structure

```
.
├── README.md             # Install, setup, and pre-tag verification checklist
├── config.yaml           # Hermes profile config: disables inherited MCP toolsets,
│                         # enables hermes-teammates with teammates.yaml roster
├── distribution.yaml     # Profile metadata (name, version, hermes_requires,
│                         # env_requires, distribution_owned file list)
├── SOUL.md               # Orchestrator rules: kanban gates, hardener handoff,
│                         # write boundary, final approval
├── teammates.yaml        # Four teammate definitions (toolsets + instructions)
├── .gitignore            # Secrets, runtime DBs, user data, infrastructure paths
├── scripts/
│   └── hardener_handoff.py   # Python CLI: artifact routing + bwrap write boundary
├── tests/
│   └── test_hardener_handoff.py   # Python unittest acceptance tests (5 tests)
├── skills/
│   ├── role-implementer/SKILL.md     # implementer standards (present content)
│   ├── role-cleaner/SKILL.md         # PLACEHOLDER stub (content missing)
│   ├── role-hardener/SKILL.md        # PLACEHOLDER stub (content missing)
│   ├── ruby/SKILL.md                 # PLACEHOLDER stub (content missing)
│   ├── ruby/references/*.md          # all PLACEHOLDER stubs (content missing)
│   ├── role-cleaner/references/*.md  # PLACEHOLDER stubs (content missing)
│   ├── role-hardener/references/*.md # PLACEHOLDER stubs (content missing)
│   └── ruby-gem-catalog/
│       ├── SKILL.md                  # vetted gem table with Context7 IDs
│       └── references/gems.json      # placeholder: {"_placeholder": "...", "gems": []}
└── references/
    ├── hardener-handoff.md           # reconstructed stub (not the original file)
    └── subagent-report-contract.md   # 5-field JSON report contract (complete)
```

Several files referenced by the layout are **PLACEHOLDER stubs** whose original
content was not included in the export: `skills/ruby/SKILL.md`,
`skills/role-hardener/SKILL.md`, `skills/role-cleaner/SKILL.md`, all of
`skills/ruby/references/`, `skills/role-cleaner/references/`,
`skills/role-hardener/references/`, and `skills/ruby-gem-catalog/references/gems.json`.
`references/hardener-handoff.md` is a reconstructed stub, not the original.
Do not treat stub content as authoritative.

## Essential commands

Run tests (Python unittest, the only test suite in this repo):

```sh
python3 -m unittest discover -s tests -v
```

or

```sh
python3 tests/test_hardener_handoff.py
```

Route implementer + cleaner JSON reports into typed file lists
(`production_files` / `spec_files`):

```sh
python3 scripts/hardener_handoff.py route IMPLEMENT.json CLEAN.json
```

Fail-closed: nonzero exit means do not proceed. Output is JSON printed to stdout.

Run a hardener command inside the Linux bubblewrap write-boundary sandbox
(`lib/`, `app/`, `db/` read-only; only `spec/` writable):

```sh
python3 scripts/hardener_handoff.py run --repo /path/to/target -- <HARDENER_COMMAND...>
```

Example from SOUL.md:

```sh
python3 scripts/hardener_handoff.py run --repo /path/to/target -- \
  bundle exec mutant --include lib --require my_app use MyApp::Orders
```

Install the profile (once pushed and tagged, e.g. `git tag v0.1.0 && git push --tags`):

```sh
hermes profile install github.com/b08x/ruby-craft-profile --alias
hermes plugins install 100yenadmin/hermes-teammates --enable   # requires Hermes >=0.21.4
hermes tools enable kanban
```

Pre-tag/runtime verification (from README.md):
- `git ls-files` — confirm zero secrets (`.env`, `auth.json`), zero SQLite ledgers
  (`*.db*`, `plugin-data/`), zero user directories (`memories/`, `sessions/`)
- In a fresh chat, `/teammates` loads `teammates.yaml` with implementer, cleaner,
  hardener, reviewer and zero validation errors
- Kanban smoke test: run a `teammate_chain` on a small Ruby class; cards land in
  Review, stop without auto-completing, `kanban_complete` unlocks the next specialist

## Architecture and control flow

The orchestrator (you, when acting as the profile's orchestrator) coordinates
the fixed roster through sequential Kanban phases:

`implementer` → `cleaner` → `hardener` → `reviewer`

1. **Chain phases** with `teammate_chain` (1–8 linked cards). Each phase lands in
   the Kanban `Review` column; parent results flow automatically.
2. **Never auto-approve.** Inspect every Review card before `kanban_complete`.
   Validate the 5-field JSON report (`status`, `summary`, `artifacts`, `findings`,
   `risks`).
3. **Loop on defects.** If a Review card fails a gate, or `cleaner`/`hardener`
   reports a production defect, use `teammate_request_changes` to reopen the
   responsible card with targeted feedback.
4. **Pass context** with `teammate_assign(source_run_ids=[...])` (up to 8,000 chars
   per summary). For stored results over 8,000 chars (up to 256 KB), page with
   `teammate_check(run_id, offset=N)`.

### Mandatory hardener handoff & write boundary

Toolset narrowing cannot restrict writes to `spec/` while keeping `lib/` read-only.
Before approving the `cleaner` card and unlocking `hardener`:

1. Save validated `implementer` and `cleaner` reports as `IMPLEMENT.json` and
   `CLEAN.json`.
2. Derive typed file lists deterministically:

   ```sh
   python3 scripts/hardener_handoff.py route IMPLEMENT.json CLEAN.json
   ```

   Do not proceed on nonzero exit. Never substitute raw `artifacts` lists for the
   derived `production_files` and `spec_files` arrays. Artifacts outside
   `lib/`, `app/`, `db/` (production roots) or `spec/` (spec root) are excluded
   (e.g. docs, configs).

3. Run hardener inside the bwrap sandbox so `lib/`, `app/`, `db/` are read-only
   and only `spec/` (or `test/`) is writable:

   ```sh
   python3 scripts/hardener_handoff.py run --repo /path/to/target -- <CMD>
   ```

   Missing `bwrap` or user-namespace support is a blocking error; never retry
   unsandboxed.

### Teammate responsibilities

- **implementer**: builds scoped Ruby 3.x+ features, CLI/ROM/Dry components,
  initial RSpec/Minitest/Cucumber tests. Toolsets: file, terminal, todo.
- **cleaner**: refactors passing code using Sandi Metz heuristics, OOD/TRUE,
  measured perf checks. Toolsets: file, terminal, todo. Only refactor passing
  code; verify RuboCop Metrics cops; re-run the test suite after every change.
  Profile (stackprof) / benchmark (benchmark-ips) before keeping any perf
  optimization (>=10-20% gain). Does not fix functional bugs or run mutation/
  security scans.
- **hardener**: scoped Mutant mutation testing, adds missing tests, lints changed
  tests with StandardRB, audits dependencies, audits rom-sql query
  parameterization. Toolsets: file, terminal, todo. **Edits test files only**
  (`spec/` or `test/`); **never modifies production code**. If a production change
  is required, record it in `findings`/`risks` and return to the orchestrator.
- **reviewer**: read-only gatekeeper. Toolsets: todo only (no file/terminal/web).
  Audits the JSON reports and returns `APPROVE` or `REQUEST_CHANGES`.

## Subagent report contract (mandatory)

Every teammate ends its response with a single fenced JSON block:

```json
{
  "status": "ok | blocked | needs_changes",
  "summary": "Concise summary of work completed and commands executed.",
  "artifacts": [
    "lib/my_app/example.rb",
    "spec/my_app/example_spec.rb"
  ],
  "findings": [
    "Exact tool outputs, RuboCop Metrics, Mutant coverage, bundler-audit, rom-sql notes."
  ],
  "risks": [
    "Unresolved issues, justified exceptions, or production changes required from another role."
  ]
}
```

- All `artifacts` paths are repository-relative with forward slashes — no
  absolute paths, no `..` traversal.
- `production_files` and `spec_files` are derived by
  `scripts/hardener_handoff.py route`, never emitted manually by teammates.

## Ruby conventions (from skills/role-implementer/SKILL.md and teammates.yaml)

- `# frozen_string_literal: true` at the top of every Ruby file.
- Weirich convention: `fail` for raising a new exception, `raise` for re-raising;
  custom domain error hierarchies; `Result` objects for expected failures.
- Modern Ruby 3.x+: `Data.define`, endless methods, pattern matching,
  `Hash#fetch`, `defined?(@var)` memoization.
- Breadth-first stepdown method ordering: public entry points → altitude-2
  private stages → altitude-3 helpers → leaf utilities.
- Consult `skills/ruby-gem-catalog/SKILL.md` before adding gems; prefer entries
  marked `"preferred": true` and check Context7 IDs when possible.
- Write unit tests (RSpec/Minitest) and acceptance specs (Cucumber/Gherkin)
  covering public interfaces only.
- Run the project test suite (`bundle exec rspec`, `bundle exec rake test`, or
  `bundle exec cucumber`) and report results in the 5-field JSON contract.

## Testing

- This repo's own tests are Python unittest under `tests/`; run with
  `python3 -m unittest discover -s tests -v` (5 tests, all passing).
- Target Ruby projects use RSpec, Minitest, and/or Cucumber depending on the
  teammate and phase; hardener adds missing tests and lints changed test files
  with `bundle exec standardrb --no-fix`.
- Hardener gates: zero unexplained Mutant survivors, clean `bundle exec
  bundler-audit check --update`, parameterized rom-sql queries, zero production
  edits during hardening.

## Gotchas / non-obvious details

- **PLACEHOLDER stubs:** `skills/ruby/SKILL.md`, `skills/role-hardener/SKILL.md`,
  `skills/role-cleaner/SKILL.md`, their `references/` files, and `gems.json`
  contain only stub notices ("content missing from export"). Restore the original
  attachments before relying on them. `references/hardener-handoff.md` is likewise
  a reconstructed stub.
- **bwrap sandbox is Linux-only and fail-closed:** `hardener_handoff.py run`
  refuses non-Linux, missing `bwrap`, failed user-namespace probe, symlinked
  spec root, spec root resolving outside the repo, and hard-linked regular files
  under `spec/`. Never retry unsandboxed.
- **Route validation is strict:** artifact paths must be non-empty strings, no
  NUL bytes, no backslashes, no absolute paths, no `.`/`..` components, and must
  be canonical repo-relative POSIX. Violations cause exit code 2.
- **config.yaml disables inherited MCP toolsets** (`inherit_mcp_toolsets: false`)
  so narrow roles (especially reviewer) cannot regain write or network tools from
  the parent session; the roster is externalized to `teammates.yaml`.
- **Reviewer is read-only** (`toolsets: ["todo"]`) — it cannot edit files or run
  commands; it only audits supplied JSON reports and issues APPROVE /
  REQUEST_CHANGES.
- **`OPENAI_API_KEY`** is listed in `distribution.yaml` `env_requires` but marked
  `required: false` — configure your preferred provider in `.env` if needed.
- A malformed `roster_file` in `teammates.yaml` fails softly to an empty roster —
  validate with `/teammates` in a fresh chat.