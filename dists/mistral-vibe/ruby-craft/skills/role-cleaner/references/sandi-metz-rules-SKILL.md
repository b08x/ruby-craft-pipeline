---
name: sandi-metz-rules
description: "Audit and refactor Ruby classes against Sandi Metz's four rules (100-line classes, 5-line methods, 4-parameter limit, 1-controller instantiation) with RuboCop Metrics verification."
---

# Sandi Metz Rules Audit Skill

Use this skill during the Cleaner phase to detect structural bloat and guide minimal, behavior-preserving extractions.

## Audit Workflow

1. Inspect each changed Ruby class and module against the four numeric thresholds in `sandi-metz-rules.md`:
   - Class <= 100 lines
   - Method <= 5 lines
   - Parameter list <= 4 arguments (prefer keyword arguments or a `Data.define` parameter object)
   - Controller / route handler instantiates <= 1 domain object
2. Verify objectively using RuboCop Metrics cops where configured:
   ```sh
   bundle exec rubocop --only Metrics/ClassLength,Metrics/MethodLength,Metrics/ParameterLists,Metrics/CyclomaticComplexity <files>
   ```
3. Refactor the highest-leverage violation first using composed methods, value objects, or collaborator extraction. Re-run tests after each extraction.
4. **Rule-breaking protocol:** Sandi Metz's rules are heuristics, not laws. You may break a rule **only** if breaking it produces measurably clearer, simpler code—and you must record the rule broken and your justification in the Cleaner JSON report's `findings`.
