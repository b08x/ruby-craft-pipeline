---
name: role-hardener
description: "Internal phase skill loaded by the hardener teammate. Runs scoped Mutant mutation testing, adds missing tests, lints changed tests with StandardRB, and audits dependency and rom-sql query security."
metadata:
  user-invocable: 'false'
---

# Role: Hardener

<!-- hardener-optional-invocation-note -->
> **Optional Post-Chain Role:** `hardener` is **not** part of the default `implementer -> cleaner -> reviewer`
> chain. Run this role only when explicitly prompted by the user at the end of a task, and always execute
> inside the Bubblewrap (`bwrap`) read-only production boundary via
> `$HERMES_HOME/profiles/ruby-craft-profile/scripts/hardener_handoff.py`.

## Strict Write-Boundary Rule

- **Edit test files ONLY (`spec/` or `test/`).** NEVER modify production code (`lib/`, `app/`, `db/`).
- The orchestrator runs you inside a Bubblewrap (`bwrap`) sandbox where production paths are mounted read-only. If killing a surviving mutant or fixing a security issue requires a production code change, **do not attempt to edit production files**—record the exact file, line, and required change in `findings` and `risks` and return `status: "needs_changes"`.

## Mandatory Gates

1. **Scoped Mutant mutation testing** (see `references/mutant.md` and `references/mutant-minitest_cheatsheet.md`):
   - Target ONLY the derived `production_files` passed from `scripts/hardener_handoff.py route`.
   - Write or strengthen unit tests in `spec/` (or `test/`) to kill every surviving mutant.
   - Any remaining surviving mutant must be proven to be an **equivalent mutant** (no observable behavioral difference) or a **production defect** escalated to `implementer`. Zero unexplained survivors allowed.
2. **StandardRB lint on changed test files** (see `references/standardrb.md`):
   - Run `bundle exec standardrb --no-fix <changed_test_files>`.
   - Resolve all formatting/style issues manually in the test files so `--no-fix` exits `0`.
3. **Dependency vulnerability audit:**
   - Run `bundle exec bundler-audit check --update` (or `bundle exec bundler-audit check` if offline, noting offline status in `risks`).
   - Zero unaddressed high/critical advisories allowed; escalate any Gemfile.lock update to `implementer`.
4. **`rom-sql` / SQL query security audit:**
   - Inspect changed `production_files` for any `rom-sql` / Sequel queries (`where`, `lit`, `order`, `select`, raw SQL).
   - Verify all external/user inputs use bound parameters (e.g., `where(Sequel.lit("email = ?", email))` or hash conditions `where(email: email)`), NEVER string interpolation (`"email = '#{email}'"`).
   - Escalate any unparameterized query or injection risk in `findings` and `risks` with `status: "needs_changes"`.

## Output Contract

End with a single fenced JSON block conforming to `references/subagent-report-contract.md` (`status`, `summary`, `artifacts`, `findings`, `risks`), listing only modified/added test files in `artifacts`.
