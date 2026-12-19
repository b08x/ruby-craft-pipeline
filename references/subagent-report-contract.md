# Subagent Report Contract

Every teammate must end its response with a single fenced JSON block matching this 5-field schema:

```json
{
  "status": "ok | blocked | needs_changes",
  "summary": "Concise summary of work completed and commands executed.",
  "artifacts": [
    "lib/my_app/example.rb",
    "spec/my_app/example_spec.rb"
  ],
  "findings": [
    "Exact tool outputs, RuboCop Metrics, Mutant coverage, bundler-audit, or rom-sql audit notes."
  ],
  "risks": [
    "Unresolved issues, justified exceptions, or production changes required from another role."
  ]
}
```

- All artifacts paths must be repository-relative with forward slashes (no absolute paths or .. traversal).
- production_files and spec_files are derived by scripts/hardener_handoff.py route, never emitted manually by teammates.
