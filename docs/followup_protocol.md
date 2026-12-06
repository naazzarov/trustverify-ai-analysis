# December follow-up protocol

Design date: 6 December 2026. This follow-up was designed after the original
pilot and the 1.5B extension were available. It leaves their protocols, code
and results intact. It addresses two questions that those experiments left open.

## Matched replication at 0.5B

Run the existing paired study runner on the locally available Qwen2.5 0.5B
checkpoint. Reuse the same 24 tasks, prompts, two API formats, three conditions,
counterbalancing, seed and output budget. The 0.5B checkpoint appeared in the
earlier pilot, but that pilot used different task variants and only JSON mode.
Disclose the checkpoint digest and runtime in the run metadata. Keep the 144
calls and scores separate from the original pilot and the November 1.5B run.
This is a same-family comparison. The planned larger 3B run remains unperformed.

Report complete correctness as the primary outcome and retain formatting,
metrics, units, rows and chart counts as separate diagnostics. Compare both
capacities on the same task set. Count all content failures, including
truncation. Do not retry content, change the prompt or select a more favorable
condition after execution. No cross-family, repeated-seed or scaling law claim
is supported by this two-checkpoint comparison.

## Compound structured faults

Use the frozen 24 extension tasks (12 synthetic and 12 World Bank). Start
from the independent SQLite answer and make three candidate reports per task:

1. **Clean control:** keep the SQLite report. Reverse paired chart labels and
   values wherever the chart has multiple groups. Label order is allowed to vary.
2. **Consistent wrong value:** increase the lexicographically first metric by
   the greater of 3.25 units and 1% of its absolute value. Copy that value into
   the chart at the matching label. The chart and metric agree with each other,
   so an internal-consistency check alone cannot detect the error. The expected
   findings are the exact metric and chart paths.
3. **Four-field fault:** increase the first metric by the same rule, replace
   the unit with `incorrect unit`, add one to the row count, and decrease the
   associated chart value by the greater of 5 units and 2% of its absolute
   value. The expected findings are the metric, unit, row count, and chart paths.

Evaluate these 72 candidates under all three checker profiles. Report
candidate rejection and exact field localization separately. Exact localization
requires the returned path set to equal the planted path set. Also report clean
false alarms. Use the same task IDs for every profile, retain every case, and
report counts without a population-level inference. These are reused tasks
with new controlled faults. They are neither new domains nor natural model errors.

Run `python3 scripts/check_compound.py --write` to archive the deterministic
results and `python3 scripts/check_compound.py` to recompute and compare them
offline. The committed artifact retains the original dataset hashes, case
definitions, candidate reports and verdicts. The original single-fault
experiment and the model replications have separate denominators.
