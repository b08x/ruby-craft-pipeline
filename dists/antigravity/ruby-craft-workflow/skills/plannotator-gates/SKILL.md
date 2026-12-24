---
name: plannotator-gates
description: Orchestrator-only contract for running human approval gates with the Plannotator CLI — interview, facts, plan, and brief-index gates. Fail-closed; no teammate ever gates its own work.
---

# Plannotator Gates

## Role

This skill is loaded by the **orchestrator only**. Every human approval gate in the planning workflow is a blocking local browser session run through the `plannotator` CLI. `planner` authors `goals/<slug>/` artifacts; you gate them.

## Preflight

Before running Plannotator gates, verify the CLI is installed:

```bash
plannotator annotate --help
```

A missing binary is a blocker reported to the user. There is no approval path that bypasses Plannotator.

## Gate invocations

Run each gate in the foreground with a long or absent timeout and wait for exit. Never kill, restart, or refresh an idle session, and never open a duplicate live session.

| Gate | Command |
| --- | --- |
| Interview | `plannotator setup-goal interview goals/<slug>/interview.json --json \| tee goals/<slug>/interview-result.json` |
| Facts (design approval) | `plannotator setup-goal facts goals/<slug>/facts-review.json --json \| tee goals/<slug>/facts-result.json` |
| Plan | `plannotator annotate goals/<slug>/plan.md --gate --json --require-approval --result-file goals/<slug>/decisions/plan.json` |
| Brief index | `plannotator annotate goals/<slug>/tasks/index.md --gate --json --require-approval --result-file goals/<slug>/decisions/brief-index.json` |

Create `goals/<slug>/decisions/` before the first `--result-file`. The result file must not already exist.

## Outcome routing

Classify only by exit code and the decision record:

- **Approved (exit 0):** record the decision in `goals/<slug>/ledger.md` and advance to the next gate.
- **Annotated (exit 1, `decision: annotated`):** dispatch `planner` with the annotations as explicit revision items for one bounded rework cycle, then re-run the same gate. Repeated annotation without convergence stops and escalates.
- **Dismissed (exit 1, `decision: dismissed`):** stop and escalate to the user.
- **Gate failure (exit 2):** startup failure, missing file, or missing result file. Stop and escalate. Never fall back to chat-based or agent-based approval.

## Records & Status Flips

After every planning gate, append a row to the planning gate table in `goals/<slug>/ledger.md`:

```markdown
| Date | Gate | Target | Decision | Feedback summary |
```

During **Implementation**, continue appending structured task entries to `goals/<slug>/ledger.md` as the **execution ledger** so future sessions and orchestrator inspections share a single source of truth:

- **Outcome & verification:** brief ID, `ACCEPTED` / `ACCEPTED PARTIAL` / `BLOCKED`, attempt number, and first-hand commands the orchestrator re-ran.
- **Baselines & cleanliness oracles:** numeric suite baselines (e.g., `spec 563/0`, `features 45/45`) and `sha256` cleanliness oracles for committed config files; rotate explicitly when a brief intentionally changes them.
- **Carried flags & scope amendments:** cross-brief follow-ups (e.g., stale references owned by a later brief) and authorized scope amendments.
- **Retry budget:** track retries used per brief (stop-condition discoveries and re-briefed subsets do not burn defect retries).
- **Stop points & architecture decisions:** pause state, active branch/HEAD, re-homed checks, and links to any `handoff.md` or rethink planning record.

Task brief `status` in `goals/<slug>/tasks/*.md` frontmatter advances only after `plan` and `brief-index` gates approve (`draft` -> `ready`). Only the orchestrator flips task status.

## Authority

Human Plannotator gates are the approval of record for planning. Passing all planning gates completes the **Planning / Brainstorming** workflow; **Implementation** does not start until the user explicitly instructs to implement.
