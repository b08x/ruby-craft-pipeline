# ruby-craft-profile

Two-workflow Ruby 3.x+ planning and engineering profile (`v0.3.0`) for **Hermes Agent** (`ruby-craft-profile`), **Antigravity CLI** (`ruby-craft-workflow`), and **Mistral Vibe** (`ruby-craft`):

1. **Planning / Brainstorming Workflow (Default):** AgileBloom-style multi-perspective stand-up + Tree of Thoughts (`planner` ↔ `devils-advocate`) authoring `goals/<slug>/`, gated by orchestrator-run `plannotator` CLI human approvals.
2. **Implementation Workflow (Explicit Opt-In Only):** Design-pattern-first Ruby 3.x+ implementation (`implementer` by default, with optional on-demand `cleaner`, `hardener`, and `reviewer`).

Planning never touches production or spec code (`lib/`, `app/`, `db/`, `spec/`, `test/`). Even after Plannotator gates approve, implementation starts **only** when you explicitly instruct it.

## Teammate & Subagent Roster

### Planning (Default)
- **`planner`** (`file`, `todo`; restricted to `goals/<slug>/`) — Runs AgileBloom stand-up proposals, Tree-of-Thoughts branch expansion, and authors `interview.json`, `facts-review.json`, `facts.md`, `goal.md`, `plan.md`, `tasks/index.md`, and flat `tasks/NNN-*.md` briefs (`status: draft`).
- **`devils-advocate`** (`todo`, read-only) — Provides Linguist/Artist/Engineer devil's-advocate critique, surfaces open questions, prunes and scores Tree-of-Thoughts branches (1–5), and audits `plan.md` + `tasks/index.md` (`APPROVE` / `REQUEST_CHANGES`).

### Implementation (Explicit Opt-In)
- **`implementer` (default)** — Builds scoped Ruby 3.x+ features, CLI/ROM/Dry components, and initial RSpec/Minitest/Cucumber tests using 1–2 orchestrator-selected design patterns indexed in `skills/ruby-design-patterns/SKILL.md` (`references/design-patterns/<pattern>.md`).
- **`cleaner` (optional)** — On-demand refactoring pass for passing code focused on design-pattern alignment, OOD/TRUE clarity, breadth-first stepdown ordering, and measured performance checks (`>=10-20%` gain).
- **`hardener` (optional)** — On-demand pass invoked only when explicitly requested. Runs scoped Mutant mutation testing, adds missing tests, lints changed tests with StandardRB, and audits dependencies and `rom-sql` queries inside a read-only Bubblewrap (`bwrap`) production boundary (`scripts/hardener_handoff.py`).
- **`reviewer` (optional)** — On-demand read-only (`todo`-only) gatekeeper auditing the supplied teammate JSON reports and issuing `APPROVE` or `REQUEST_CHANGES`.

See `SOUL.md` and `teammates.yaml` for canonical rules.

---

## Using the Antigravity Plugin (`ruby-craft-workflow`)

### 1. Prerequisites
- **Antigravity CLI (`agy`)**
- **`plannotator` CLI** on `PATH` for planning human approval gates (`plannotator annotate --help`)
- **Linux `bwrap`** (user namespaces enabled) if you plan to invoke `ruby-craft-hardener`

### 2. Export, Validate, and Install

```sh
# Regenerate dists/antigravity/ruby-craft-workflow/ from Hermes sources
python3 scripts/export_antigravity_plugin.py

# Validate the plugin bundle strictly
agy plugin validate dists/antigravity/ruby-craft-workflow --strict

# Install and enable the plugin in Antigravity
agy plugin install ./dists/antigravity/ruby-craft-workflow
agy plugin enable ruby-craft-workflow
agy plugin list
```

> **Note:** `dists/antigravity/ruby-craft-workflow/` is generated. Edit root files (`distribution.yaml`, `SOUL.md`, `teammates.yaml`, `skills/`, `references/`, `scripts/hardener_handoff.py`) and re-run `export_antigravity_plugin.py` rather than hand-editing `dists/`.

### 3. Using the Plugin for Planning (Default)

1. Start a session with the `ruby-craft-workflow` agent (or invoke `/ruby-craft-pipeline` with a feature/architecture idea).
2. Because Planning is the default, the orchestrator acts as Scrum Leader and stages `ruby-craft-planner` ↔ `ruby-craft-devils-advocate` via `run_workflow` (`phase`, `agent`, `parallel`, `pipeline`) rather than a single monolithic turn:
   - **Stage 1 (Stand-up & Brainstorm):** `ruby-craft-planner` surfaces open questions & `C1..C6` (`skills/brainstorm/SKILL.md`); `ruby-craft-devils-advocate` critiques, sets ToT eligibility checks, and prunes to top 2–3 branches.
   - **Stage 2 (Tree of Thoughts):** `parallel(...)` fans out `ruby-craft-planner` per retained branch (`skills/tree-of-thoughts/SKILL.md`); `ruby-craft-devils-advocate` scores 1–5 and selects/synthesizes the winner.
   - **Stage 3 (Goal Package Authoring):** `ruby-craft-planner` writes `goals/<slug>/` (`interview.json`, `facts-review.json`, `facts.md`, `goal.md`, `plan.md`, `tasks/index.md`, `tasks/NNN-*.md`); `ruby-craft-devils-advocate` reviews `plan.md` + `tasks/index.md`.
3. The orchestrator runs the blocking `plannotator` CLI gates in sequence (`interview` → `facts` → `plan` → `brief-index`), records decisions in `goals/<slug>/ledger.md`, and flips approved task briefs from `draft` to `ready`.
4. **Planning stops here** — no production or test code is modified.

### 4. Using the Plugin for Implementation (Explicit Opt-In)

1. Explicitly ask the orchestrator to implement (e.g., *"Implement `goals/<slug>/plan.md`"* or *"Implement task `001` from `goals/<slug>/tasks/`"*).
2. The orchestrator consults the index in `skills/ruby-design-patterns/SKILL.md`, selects **1–2** pattern cards from `references/design-patterns/<pattern>.md`, and dispatches `ruby-craft-implementer` alone via `invoke_subagent`.
3. After `ruby-craft-implementer` returns its 5-field JSON report and passes verification, optionally request:
   - `ruby-craft-cleaner` (OOD/TRUE refactor + measured perf)
   - `ruby-craft-hardener` (scoped Mutant/StandardRB/`bundler-audit` inside `scripts/hardener_handoff.py route` + `bwrap` `run`)
   - `ruby-craft-reviewer` (read-only audit of supplied JSON reports)

---

## Using the Mistral Vibe Plugin (`ruby-craft`)

### 1. Prerequisites
- **Mistral Vibe** with Agent Plugins 1.0 support
- **`plannotator` CLI** on `PATH` for planning human approval gates (`plannotator annotate --help`)
- **Linux `bwrap`** (user namespaces enabled) if you plan to invoke `rubyCraft:hardener`

### 2. Export and Install

```sh
# Regenerate dists/mistral-vibe/ruby-craft/ from Hermes sources
python3 scripts/export_mistral_vibe_plugin.py

# Install globally (or copy to .vibe/plugins/ruby-craft/ for project scope)
cp -r dists/mistral-vibe/ruby-craft ~/.vibe/plugins/ruby-craft
```

Then run `/reload` inside a Vibe session to load the plugin.

> **Note:** `dists/mistral-vibe/ruby-craft/` is generated. Edit root files (`distribution.yaml`, `SOUL.md`, `teammates.yaml`, `skills/`, `references/`, `scripts/hardener_handoff.py`) and re-run `export_mistral_vibe_plugin.py` rather than hand-editing `dists/`.

### 3. Delegation, Namespacing, and Optional Orchestrator
- Follows the same two-workflow contract as above (Planning by default, Implementation on explicit request only).
- Plugin subagents (`agent_type = "subagent"`, strict snake_case TOML under `ai.mistral.vibe/agents/`) are invoked via `task(agent="rubyCraft:<role>")`: `rubyCraft:planner`, `rubyCraft:devils-advocate` (`safe`, read-only), `rubyCraft:implementer`, `rubyCraft:cleaner`, `rubyCraft:hardener` (`scripts/hardener_handoff.py` `bwrap` boundary), and `rubyCraft:reviewer` (`safe`, read-only).
- Plugin skills are namespaced as `rubyCraft:<skill-name>` (orchestrator entry: `rubyCraft:ruby-craft-pipeline`), and the 17 design-pattern cards export to both `references/design-patterns/` and `ai.mistral.vibe/knowledge/<pattern>/KNOWLEDGE.md`.
- **Optional standalone orchestrator (`vibe --agent ruby-craft`):** `templates/agents/ruby-craft.toml` and `templates/prompts/ruby-craft.md` live outside `ai.mistral.vibe/agents/` and are **not** auto-loaded by Vibe. Copy them to `~/.vibe/agents/ruby-craft.toml` and `~/.vibe/prompts/ruby-craft.md` if you want a dedicated main agent.

---

## Using the Hermes Profile (`ruby-craft-profile`)

### Install & Setup

Once pushed and tagged (`git tag v0.3.0 && git push --tags`):

```sh
# 1. Install the profile distribution
hermes profile install github.com/b08x/ruby-craft-profile --alias
# 2. Install and enable the hermes-teammates plugin (requires Hermes >=0.21.4)
hermes plugins install 100yenadmin/hermes-teammates --enable
# 3. Enable the Kanban toolset (disabled by default on fresh installs)
hermes tools enable kanban
# 4. Verify Plannotator CLI is available for Workflow 1 gates
plannotator annotate --help
# 5. Restart the gateway or CLI session and start a new chat so tools register
```

### Pre-Tag & Runtime Verification Checklist

1. **Leak check:** Run `git -C "$HERMES_HOME/profiles/ruby-craft-profile" ls-files` and confirm zero secrets (`.env`, `auth.json`), zero SQLite ledgers (`*.db*`, `plugin-data/`), and zero user directories (`memories/`, `sessions/`).
2. **Roster check:** Inside a fresh chat, run `/teammates` and confirm it loads `$HERMES_HOME/profiles/ruby-craft-profile/teammates.yaml` with all 6 teammates (`planner`, `devils-advocate`, `implementer`, `cleaner`, `hardener`, `reviewer`) and zero validation errors (a malformed `roster_file` fails softly to an empty roster).
3. **Planning-by-default smoke test:** Present a new Ruby feature idea without asking to implement. Verify the orchestrator runs `planner` ↔ `devils-advocate` via `teammate_chain`, authors `goals/<slug>/`, runs `plannotator` gates, and stops without touching `lib/` or `spec/`.
4. **Implementation smoke test:** Explicitly ask to implement a small Ruby class (or an approved brief). Verify the orchestrator selects 1–2 pattern paths via `skills/ruby-design-patterns/SKILL.md` (`references/design-patterns/<pattern>.md`), dispatches `implementer` alone via `teammate_assign`, stops in `Review` without auto-completing, and does not auto-dispatch `cleaner`, `hardener`, or `reviewer`.
5. **Optional passes check:** When `hardener` is explicitly requested, verify it routes `IMPLEMENT.json` (and `CLEAN.json` if `cleaner` ran) through `$HERMES_HOME/profiles/ruby-craft-profile/scripts/hardener_handoff.py` inside `bwrap`.

## Development & Tests

Run the acceptance test suite (Python `unittest`, 11 tests covering `hardener_handoff.py`, `export_antigravity_plugin.py`, and `export_mistral_vibe_plugin.py`):

```sh
python3 -m unittest discover -s tests -v
```

See `CHANGELOG.md` for release history.
