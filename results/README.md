# Recorded experimental evidence

The original controlled benchmark and model pilots were executed on 10 November 2026.
The separate paired extension was executed on 20 November 2026. Model-call timestamps are UTC.

- `fault_injection.json`: 48 held-out datasets, one clean report and seven single-fault
  reports per dataset, evaluated with three profiles. 1,152 profile evaluations. There
  are 336 faulty reports per profile, not 1,152 independent faulty observations.
- `live_pilot.json`: actual Qwen2.5 0.5B calls on 24 tasks. `raw/` contains all 72 requests
  and responses, including malformed outputs. No response is silently retried.
- `qwen-1.5b/live_pilot.json`: the disclosed second-model capacity check, with another
  72 raw calls in its `raw/` subdirectory. Same prompts, seed, limits and datasets.
- `live_metadata.json` and its second-model counterpart record model digests, hardware,
  runtime settings, task-file hashes and the relevant protocol hash.
- `secondary_diagnostics.json`: **exploratory** field decomposition. Numeric correctness
  does not include units, row count, chart fields or narrative. It supplements, not replaces,
  the prespecified full structured correctness outcome.
- `live_progress.json` files are complete task-level checkpoints retained for transparency.
  `*-run.log` files are captured orchestrator progress, not separate experiments.

Experiment-time protocol versions are preserved in repository commit `d16d1a0`; the hashes in the recorded metadata identify those versions. Current `docs/protocol_v1.md` and `docs/protocol.md` retain the experimental specification, including the capacity-check amendment, with editorial cleanup. This project was not
externally preregistered. Model-call count and output-token limits are matched between
review branches, but available computation and prompt length differ.

Primary full-report correctness is 0/24 for every generation condition in both models.
The 1.5B model's feedback branch has 19/24 correct numeric mappings versus 0/24 for
self-review, while report formatting and chart requirements still fail. Deterministic
recomputation gives 24/24 on those task subsets and is conventional tool execution.

Do not interpret the mutation study's designed coverage as model error prevalence, or
the deterministic result as whole-report truth. The repeated task templates limit the
interpretation of uncertainty intervals and transfer to real analysis.

## Completed paired extension

`study/qwen2.5-1.5b/` contains all 144 actual requests/responses, immutable context
metadata, task checkpoints, group summaries and paired comparisons. It evaluates
24 new tasks (12 synthetic and 12 World Bank) × two output formats × three conditions.
`python3 scripts/check_study.py` independently reconstructs requests and scores offline.

Initial schema compliance is 20/24 in JSON mode and 23/24 with schema constraints.
Numerical mappings after feedback are correct on 19/24 and 18/24 respectively;
complete correctness stays 0/24 in every condition. Three truncated schema completions
remain scored. These are separate observations from the original pilot.

The planned additional 3B capacity was not acquired or run. The realized-scope note
in `docs/extension_execution_note.md` preserves the timing and reason for this reduction.
The November release contained 288 actual calls across the pilot and extension.

## December follow-up

`study/qwen2.5-0.5b/` contains 143 completed responses on the matched tasks,
formats and conditions, plus one recorded provider abort. Across both paired runs
and the pilot, 431 responses out of 432 planned slots were completed.
`availability.json` keeps unavailable slots separate from incorrect answers.
`compound_validation.json` archives 72 separate controlled candidates, their
planted paths and the verdicts from all three profiles. It contains no model calls.
Recompute it with `python3 scripts/check_compound.py`.

See the [frozen follow-up protocol](../docs/followup_protocol.md) and [execution note](../docs/replication_execution_note.md).
