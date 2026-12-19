# StandardRB Linting for Hardener

During the Hardener phase, lint **only** the test files you created or modified—never run `--fix` globally or touch production files.

## Command

```sh
bundle exec standardrb --no-fix spec/path/to/changed_spec.rb
```

For Minitest suites:

```sh
bundle exec standardrb --no-fix test/path/to/changed_test.rb
```

## Rules

1. Always pass `--no-fix` so StandardRB acts as a strict, read-only verifier and never mutates files outside your intended test edits.
2. Fix any reported offenses manually in the changed test files, then re-run `bundle exec standardrb --no-fix <changed_test_files>` until exit status is `0`.
3. Record the exact command and exit status in `findings` inside the 5-field JSON report.
