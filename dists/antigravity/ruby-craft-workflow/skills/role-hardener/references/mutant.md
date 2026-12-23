# Scoped Mutant Mutation Testing Guide

Mutant verifies that your test suite actually detects behavioral regressions by mutating AST nodes in production methods and checking whether tests fail.

## Scoped Execution

Always scope Mutant to the exact subjects corresponding to the derived `production_files` (never run Mutant across an entire repository during a single feature handoff).

### RSpec Integration

```sh
# Target a specific class or namespace
bundle exec mutant run --include lib --require my_app --use rspec 'MyApp::Orders::Calculator*'

# Target a single instance or class method
bundle exec mutant run --include lib --require my_app --use rspec 'MyApp::Orders::Calculator#total'
bundle exec mutant run --include lib --require my_app --use rspec 'MyApp::Orders::Calculator.call'

# Limit to subjects changed since a git ref (when supported by config)
bundle exec mutant run --since HEAD~1 --use rspec 'MyApp::Orders*'
```

### Minitest Integration

See `references/mutant-minitest_cheatsheet.md` for Minitest flags, `cover` declarations, and subject matching.

## Interpreting Results

- **Killed:** A test failed when the mutation was applied (good).
- **Alive (Surviving):** All selected tests still passed despite the mutation.
  1. **Missing test coverage:** Add a focused test asserting the mutated behavior (boundary value, nil check, error message, return value).
  2. **Dead / redundant production code:** Cannot be edited by Hardener—escalate in `findings` and `risks` with `status: "needs_changes"`.
  3. **Equivalent mutant:** Mutation produces identical observable behavior (e.g., `select` vs `find_all`). Document the exact mutant diff and justification in `findings`.

## Zero-Unexplained-Survivors Gate

The Hardener phase passes Mutant only when `Alive == 0` OR every alive mutant is explicitly documented as either an equivalent mutant or an escalated production defect.
