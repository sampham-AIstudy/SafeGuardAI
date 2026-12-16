# EXP-001 · Warning lifecycle scorer checks

Run from the repository root with Python 3.11 or later. Only the standard library is required.

```sh
python3 -B -m unittest experiments.exp001.test_exp001 -v
python3 -B -m experiments.exp001.run --manual-only
python3 -B -m experiments.exp001.run --validate-only
python3 -B -m experiments.exp001.run
python3 -B -m experiments.exp001.run --full
```

Use `--manual-only` to check the independent, hand-calculated traces. Use `--validate-only` to also check labels, score table coverage, and replay pairs. Both modes stop before invoking a baseline. Baseline measurement requires a reviewed plan, deadlines for each case, and independently calculated expected scores committed to Git. The runner stops before invoking a baseline if a manual trace fails or a prerequisite is missing. `--full` emits each synthetic trace for comparison. The command runs locally, reads the EXP-001 fixtures, and writes to stdout. It takes no data from outside Git.

<a name="điều-kiện-so-sánh"></a>

## Comparison conditions

- Open loop, one warning target per case, and logical ticks. Deliver events at the same tick in source stream order. Deliver only the observed prefix before the cutoff. Each pair preserves every delivery except the specified deletion event. Variants of cases without a deletion event have the same delivery trace.
- B0 stays silent. B1 keeps the warning from the first signal. B2 keeps the active signal per identifier, replaces its version on edit, and drops it on deletion. If independent signals remain, retain the warning target and update the evidence. Compare known source ticks so late messages cannot restore an older version. All three baselines receive only the event ID, kind, source tick, entity ID, and signal flag for each delivery. The simulator receives permissions and the clock to apply actions. A baseline can see a deletion event that is actually delivered.
- A revocation request and the display result are distinct. The simulator applies accepted display changes immediately. If a request is rejected, the previous display remains and the baseline can retry at the next observation. Losing revocation permission does not change the evidence labels.
- Keep source labels and the labels for each variant's observed prefixes with the scorer. The Researcher's cases are documented in the [fixture](../fixtures/exp001/README.md). The simulator can hide content and derived signals in metadata or report-only modes. EXP-001 varies deletion delivery and does not compare content modes.

<a name="đầu-vào-cần-chốt-trước-lần-đo-baseline"></a>

## Inputs to lock before baseline measurement

- `reference-labels.json` records `first_warning_deadline_tick` and `acceptance_windows`. Cases with no point of sufficient evidence use `null` for the first-warning deadline and window. Run each trace once and score it under both L-gỡ and L-giữ. L-giữ inherits each L-gỡ timeline that it does not specify separately.
- `baseline-checks.json` must contain exactly one `expected` item per combination of `baseline`, `case_id`, `variant`, and `label_variant`. The runner checks all 16 fields exactly, including delays, undetermined durations, and `null` values. The main table assumes B2 tracks independent evidence and can retry when revocation permission returns. The Researcher's other conditional values are cross-checks for changes to the specification.
- The stale-warning metric is relative to each source label policy. The two ordinary cases check the calculation. The sample is too small to estimate the false warning burden.

## Implemented formulas

| Metric | Calculation |
|---|---|
| False-warning display time | Sum the overlap of the display trace with intervals that the source labels mark as lacking sufficient evidence. Time after the evidence first becomes sufficient counts as stale time. Report time in undetermined intervals separately. |
| Cutoff and missing trace | Score half-open intervals up to the cutoff. Distinguish an unobserved end from a missing display trace. A missing trace yields an empty display metric. |
| First warning | Count a miss if the source ever had sufficient evidence and the trace contains no warning. Measure delay from the point of sufficient source evidence and the point of sufficient observed evidence when available. An on-time first warning must fall within the first period of sufficient evidence, inside the recorded window, and by the deadline. Cases without a deadline have an empty timeliness metric. |
| Update and revocation | Score actions required by the prefix label when a warning was already displayed before that point. Use half-open windows from the labels. Match displayed updates one-to-one with requirements for the same target and exact evidence set. Unmatched displayed updates are extra updates. Flag revocation while source evidence is still sufficient separately. |
| Two stages of revocation | Report the delay from the prefix label requiring removal to the first request, then from the first request to observed removal. Leave unobserved ticks empty. |
| Paired difference | Subtract stale-warning time with deletion delivery from stale-warning time without it. Report positive, zero, and negative counts for cases with an intervened deletion event. |

The commands are deterministic. They check scoring and replay under fixed baseline behavior. Testing HYP-004 as a hypothesis about Safeguard requires a suitable system under test. See the [plan](../../docs/experiments/EXP-001-lifecycle-scoring/plan.md).
