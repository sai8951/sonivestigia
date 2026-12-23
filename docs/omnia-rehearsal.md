# Omnia 0.2.0 evaluation runner rehearsal

[← README · Documentation](../README.md#documentation) · [Protocol](omnia-evaluation.md) · [Release checklist](release-0.2.0.md)

**Development only.** See the [integrity retest](#integrity-retest) for the current runner.
The [final execution procedure](omnia-run.md) adds the authorization and
separation checks and records the subsequent installed-wheel rehearsal.

The [runner](../benchmarks/omnia_evaluate.py)
reproduced the [previous development results](omnia-validation.md)
at their reported precision. The independent split remains closed.
This run used the source checkout at f110105 with the benchmark changes
in this revision, macOS 27.2.1 arm64, Python 3.13.18 and NumPy 2.5.5.

## Reproduce

From the repository root with NumPy and pytest available, use a new
output directory outside the checkout. Allow about 1.2 GB of temporary
disk space for the PCM spool.

```sh
PYTHONPATH=src python -m benchmarks.omnia_evaluate /tmp/omnia-dev-run
python -m pytest -q
```

The only argument is the destination. The runner always generates seeds
0–19 in the [original fixture order](../benchmarks/windows.py), with
integer reference indices requested before conversion to seconds. The
existing benchmark still defaults to seconds. No search or recordings
are involved. The runner validates all keys, durations, reference counts,
spacing, edge margins, hop offsets and distinct PCM hashes before analysis.
It verifies each spool entry again before calling omnia.analyze with all
outputs at the original rate. Matching uses 7,056,000 integer ticks per
second, common to all three rates. No frame or delay correction is applied.

- manifest.json contains input keys, source groups, hashes and starts.
- predictions.json adds frame indices, indexed matches with signed tick
  errors and unmatched reference and prediction indices, all zero-based.
- report.json includes file hashes, runtime details, 27 positive and
  12 negative cells, grouped summaries and decisions. Null means undefined.
  Exit zero requires a development pass. An exception or incomplete report
  invalidates the run. Keep these generated artifacts outside Git.

## Observed results

All 780 ten-second clips were accounted for. Across 540 positive clips,
9,718 of 9,720 starts matched, with six extra detections. Precision was
0.999383, recall 0.999794 and **F1 0.999589** (minimum 0.90).
Each family exceeded the 0.80 recall requirement.

| Family | TP | FP | FN | Recall | Median signed ms | Median absolute ms | p95 absolute ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Impulse | 3240 | 2 | 0 | 1.000000 | −3.08 | 3.45 | 9.39 |
| Burst | 3238 | 2 | 2 | 0.999383 | +2.45 | 4.68 | 10.57 |
| Decay | 3240 | 2 | 0 | 1.000000 | −1.63 | 3.45 | 9.39 |
| Pooled | 9718 | 6 | 2 | 0.999794 | −1.00 | 3.76 | 9.85 |

Median absolute error was below 12 ms. Of 240 control clips, the steady
tone and ramp had zero detections. Stationary noise and filtered noise
had one each in ten minutes each. The pooled rate was **2 / 40 = 0.05
per minute** (maximum 1). All four development criteria passed.

Both misses occurred on +10 dB bursts, reference index 7 at 44,100 Hz
(seed 13) and index 3 at 48,000 Hz (seed 4). All six extra positive
detections and both control detections occurred at frame 1 (11.61 ms)
at 48,000 Hz with seed 1. The six positive variants share the same
initial noise before the first scheduled attack. The controls use that
noise and its filtered derivative. These eight observations are correlated.
Keep startup in the denominator and retain all eight detections. This
pattern alone cannot distinguish startup effects from input fluctuations.
The [low-frequency](omnia-low-frequency.md) and [periodic mixture](omnia-periodic.md)
limitations still apply outside this control population.

## Verification and remaining work

All 129 tests passed, including eight [runner cases](../tests/test_omnia_evaluate.py)
covering both ±25 ms boundaries and one sample outside, ties, duplicates,
empty predictions, exposure, inclusive gates and malformed grids.

- Manifest SHA-256 — `0e8709d2ace5b4aa93b783cb60dd6a1670748e22d1dad341c04d9ac2458b29ed`
- Predictions SHA-256 — `aa3faad7dd5bf8fd45659faf8b9830f16318cb81bc16578aaba6fa6b4b89776a`

Before any independent run, review the scorer and a separately authorized
split configuration, freeze the installed candidate and environment,
audit source overlap and complete every
[entry condition](omnia-evaluation.md#p0--permission-to-start).
This rehearsal supplies no independent release verdict.

## P0 runner review and entry decision

**Hold independent evaluation.** Review date 2026-12-23 UTC.
The reviewed source was [0e30216](https://github.com/sai8951/sonivestigia/commit/0e3021669b6646dbb41d6177515f1c139c14b858).
The development scores are reproducible. A release candidate, verified
run record and permission to open the split are still outstanding.
No reserved inputs or private recordings were accessed or generated.

### Scoring review

Repeated the commands above on the same native environment in a new
temporary directory. All 129 tests passed. The complete report was
byte-identical to the previous run, including the manifest and prediction
digests. Recomputed both file hashes and compared all 780 manifest rows
with their prediction records.

A separate calculation enumerated eligible predictions for each original
sample s at rate r using 40 × |256kr − 22050s| ≤ 22050r for frame k.
It sorted by distance, frame and index, computed rational time differences
and checked that each selected prediction was consumed only once.
The minimum reference spacing of 250 ms exceeds the 50 ms matching
interval, so no two references compete. This argument applies only to
isolated events. The 7,056,000 Hz integer clock represents every sample
and frame exactly at the three specified rates.

- All matched indices, signed errors, misses and extras agreed. Recounting
  references and predictions reproduced 9,718 TP, six FP, two FN and
  two control detections in 2,400 seconds.
- Cross-checked 27 positive and 12 control cells, three family and four
  control summaries and both pooled results. Ratios agreed and timing
  differences were below 1e−10 ms using Python statistics with inclusive
  quantiles. Gate comparisons include equality. No matches gives invalid.
- The generator preserves original starts and RNG order. Generation and
  validation both restrict the grid to development seeds. The public API
  receives the original rate and all outputs with no parameter search.
  The development CLI has no independent mode.

### Record integrity findings at 0e30216

In six separate in-memory copies of the valid development rows, changed
only the first row and called the runner's report function directly.
Every case still returned pass. No files were altered.

| Single change | Why it passed | Required check before independent use |
| --- | --- | --- |
| Set group to −1 | Grid validation reads the key only | Bind group to seed across all rates and conditions |
| Replace dtype, generator digest or PCM digest with an invalid string (three trials) | The validator checks PCM digest uniqueness but trusts metadata | Verify dtype, pinned generator digest, hash format and equality with the frozen manifest and PCM |
| Empty the frame list while retaining matches | Aggregation trusts stored pairs | Verify integer frame bounds and recompute matches from original frames and references |
| Empty the pair list while retaining predictions and misses | TP is counted from pairs alone | Enforce TP + FN = reference count and TP + FP = prediction count per clip, with unique complete index partitions |

The normal CLI constructs rows internally, checks the spool against the
PCM digest and never imports an external score file. These probes expose
a gap in validation of inconsistent records. They do not demonstrate
incorrect detection on the recorded rehearsal. Before opening the split,
add regression cases for all six changes, require invalid or an explicit
abort, and reproduce the clean development results. Include cross-checks
against the saved manifest before accepting a verdict. A failed run must
retain its error log and partial progress. The current temporary spool
disappears on exit and predictions are saved only after the full loop.

### Additional development measurements

One-off NumPy probes on the source checkout supplemented the regression
suite. Preserve these checks in the candidate test record when rerunning.
They are outside the attack-score denominators.

| Probe | Result |
| --- | --- |
| Silence (one and 2,048 samples), constant 1e−7 input (2,048 samples) | Expected counts and inactive masks, zero attacks |
| 4,096-sample tones at bins 3, 8, 16, 33, 70, 140, 280 and 440 of a 1,024-point transform | Correct dominant band and centroid within one bin on interior frames |
| Eight-second linear chirp, 30 to 10,750 Hz at 22,050 Hz | Band sum matched level squared throughout. Direct complex DFT band sums agreed at frames 0, 2, 100, 300, 600 and the final frame, including padding (rtol 1e−6, atol 1e−12). Weighted mean square agreed within 1e−6 relative. |
| Chirp gains 0.5 and 2 | Level and power scaling within 1e−5 relative. Shares and change agreed within 1e−5 absolute. |
| Equal RMS 750 and 3,000 Hz tones and seed 7 white noise | Ordered median centroids and higher median noise flatness |
| 750 Hz carrier with 50% sinusoidal modulation at 4 Hz over eight seconds | Strongest non-DC interior level peak 4.018 Hz, dominant band stable |

### Entry checklist status

| Protocol requirement | Review outcome and remaining evidence |
| --- | --- |
| Candidate and environment | Open. Source identity and native versions are known. Metadata is still 0.1.0. Freeze the installed candidate wheel, hardware, lockfile, RNG, command, reviewer and empty report before evaluation. |
| Core and Mono | Source unchanged from v0.1.0, existing regressions green. Keep the installed upgrade rehearsal in P1. |
| Omnia contract and development checks | Source confirms 22,050 Hz, hop 256, windows 1,024 and 512, 43-hop history, strict score > 5, one-hop lookahead and four suppressed hops. Selection, invalid input, masks and native partition tests passed. Repeat on the pinned candidate and reconcile [runtime evidence](omnia-validation.md) before sign-off. |
| Runner | Scoring review complete on development inputs. Record integrity, failure logging and review of a separate approved configuration remain open. Preserve the development-only default. |
| Separation | Tracked calls to windows.fixtures in windows, omnia_low, omnia_stream and omnia_evaluate use 0–19. Earlier reports reserve 100–119. Repository evidence cannot certify external run history. Obtain a source/session inventory and prior-run attestation before opening. Compare hashes only after authorization. |
| Listening and claims | [Deferral recorded](omnia-validation.md#exploratory-review-of-25-recordings) after this review. The [first-use walkthrough](release-0.2.0.md#first-use-walkthrough) is complete. First-time reader feedback remains open. |
| Authorization | Closed. Obtain explicit permission tied to the reviewed candidate and protocol after resolving the above. No release decision follows from this review. |

Reviewed SHA-256 values for change detection:

- windows.py — `0c91423a7b654fd4ee6f333f0118d0754a93373dda101ec62343ddc46c57028b`
- omnia_evaluate.py — `850f511753b0bf426cef0ef742468b193fc9c9365aa64e7966a61f7cff2fab1b`
- omnia-evaluation.md — `b3b4e43ca1cc953b4375d149aa6df79935e4e2cafa67ffcc8f8b9440ff7bf523`

## Integrity retest

**Development checks passed. Independent evaluation remains closed.**
This follow-up supersedes the record integrity finding for the current
runner. The thresholds, detector and generator are unchanged.

The original report function trusted stored matches and only checked
part of the input metadata. A damaged record could therefore keep a
passing score. The current function requires the pre-analysis manifest
and its original digest. It verifies the saved bytes, grid, source groups,
generator hash, dtype, PCM digest format and agreement with each manifest
entry. The CLI also checks the actual PCM bytes before analysis. It checks
integer frame bounds and ordering, then recomputes the matches, signed
errors and both unmatched lists before aggregating. Repeated predictions
remain eligible for duplicate penalties under the protocol.

### Three distinct outcomes

Repeated the full 780-clip development run with the commands above.
On separate in-memory copies of those results, repeated the original six
first-row edits and constructed low-scoring but internally consistent
records by recomputing matches after changing predictions.

| Probe | Observed outcome |
| --- | --- |
| Original development outputs | Pass. All 39 cells and all totals unchanged |
| Wrong group, dtype, generator or PCM digest, each tested separately | Four rejected before scoring |
| Remove frames or remove pairs while keeping the other fields | Two rejected before scoring |
| Add five early detections per positive clip, replacing predictions before frame 26 | Fail on pooled F1 only |
| Drop burst detections for development seeds 0–4 | Fail on burst recall only |
| Predict one hop after the first frame at or after each start | Fail on median timing only |
| Predict one attack in every control clip | Fail on control rate only (6/minute) |
| Remove all detections and recompute all matches | Invalid because timing is undefined |

The clean run reproduced 9,718 TP, six FP and two FN, F1 0.999589,
median absolute error 3.76 ms and two control detections in 40 minutes.
The manifest and prediction hashes matched the earlier rehearsal.
Only the runner hash changed in report.json, to
`4b0f6ffce183380e9f80a4273fb57b0b7468b695266015602123fc04291e28dd`.

All 147 tests passed. The [regression tests](../tests/test_omnia_evaluate.py)
use a validated metadata-only development grid to exercise the six edits,
a plausible but incorrect hash, altered manifest bytes, invalid indices,
unmatched lists, isolated gate failures, missing timing and interruption.
A caught exception or keyboard interrupt during analysis writes error.log
and partial.json with completed rows and propagates the error. An abrupt
process kill or disk failure may prevent those writes.

These checks establish internal consistency with a trusted run manifest.
They cannot authenticate a replacement of both the data and the trusted
digest, or prove that a self-consistent set of predictions came from a
particular wheel. Candidate identity, artifact custody and the remaining
[entry checks](release-0.2.0.md#independent-evaluation-entry-conditions)
still require review.

## Independent configuration and report rehearsal

**Configuration fixed. Independent run unstarted.** The
[blank report](omnia-report.md) contains the machine-readable settings,
entry record, evidence fields, gate table, all condition rows and final
review. The [protocol](omnia-evaluation.md) remains the authority for
scoring and for a one-time authorization. The [candidate wheel and
native environment](release-0.2.0.md#native-evaluation-candidate) remain
unchanged. The scorer file below supersedes the original rehearsal
runner for split validation. Matching, metrics, thresholds, generator
and package code are unchanged.

### Population and record format

The two configurations must be identical except for split and seed list.
The development run uses 0–19. The reserved range 100–119 appears only
as configuration metadata in this rehearsal. The generation command
still has no independent mode or arbitrary seed argument. Rendering a
blank form does not invoke the generator. A development report cannot
be relabeled as independent and pass the grid check.

- Each manifest is a JSON array in generator order. Each object has
  `key = [seed, input_rate_hz, family_or_control, bed]`, integer
  `group = seed`, integer `samples = 10 × input_rate_hz`, `dtype = "<f4"`,
  lower-case SHA-256 strings `sha256` (PCM bytes) and `generator`
  (windows.py bytes), and `starts` (integer input sample indices).
  The rates, positive families and bed strings are listed in the form.
  Each control uses the literal bed string `negative`. Require 18 starts
  on every positive and zero on every control.
- Require every key exactly once across 20 groups. Keep all related rates,
  backgrounds and gain variants in their group. Reject incomplete grids,
  within-run PCM duplicates and unapproved input types. Before opening,
  review source lineage and prior runs without touching reserved PCM.
  After authorization, check the new manifest against the exclusion
  inventory **before scoring**. Stop on overlap. Exclude development
  derivatives, recordings, stress tests and tuning trials. Never drop a
  difficult clip, replace a seed or omit a failed cell.
- Prediction records extend each manifest row with integer `frames`,
  `pairs` containing zero-based reference and prediction indices and
  signed `ticks`, plus unmatched `missed` and `extra` indices. One second
  equals 7,056,000 ticks. Preserve full precision in report.json.
  The Markdown view rounds only after the numerical verdict.
- Expect 27 positive cells of 20 clips and 360 starts each, plus 12
  negative cells of 20 clips and 200 seconds each. Keep totals, individual
  family results, all controls and reviewer fields. Report missing evidence
  as invalid. A blank or interrupted run cannot count as a pass.

### Development-only verification

From the reviewed checkout with the frozen native environment, use a new
output directory and keep generated reports outside the source tree.
The following commands run only the development split.

```sh
set -eu
unset PYTHONPATH
export PYTHONNOUSERSITE=1 PYTHONHASHSEED=0
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
P=dist/p0-020/env/bin/python
D=$(mktemp -d)
"$P" -m benchmarks.omnia_report --blank > "$D/blank.md"
cmp docs/omnia-report.md "$D/blank.md"
"$P" -m benchmarks.omnia_evaluate "$D/dev" > "$D/log"
"$P" -m benchmarks.omnia_report --development "$D/dev" > "$D/preview.md"
"$P" -I -m pytest -q -c /dev/null tests
```

The [report tool](../benchmarks/omnia_report.py) checks the protocol,
generator and scorer file hashes, recorded runtime, manifest and prediction
digests. It recalculates the saved metrics and decisions from the records
before rendering. Wheel identity, the lock, authorization and external
source lineage require separate evidence in the run record.

| Development criterion | Evidence | Result |
| --- | --- | --- |
| Pooled F1 | 19,436 / 19,444 | 0.999589 |
| Impulse, burst and decay recall | 3,240, 3,238 and 3,240 matches out of 3,240 each | 1.000000, 0.999383, 1.000000 |
| Absolute timing error | 9,718 matched starts | Median 3.759779 ms, p95 9.847066 ms |
| Control detections | 2 in 40 minutes | 0.05/min |

All 780 development clips reproduced the [previous rehearsal](#integrity-retest).
The report JSON differed only in the scorer digest. All 150 tests passed,
including empty form reproduction without fixture generation, split
mismatch rejection, a changed cell count and a changed predictions file.
No independent or recording data were used in this rehearsal.

| Reviewed file | SHA-256 |
| --- | --- |
| benchmarks/omnia_evaluate.py | `45f3a38097d1ddf2a329c7ed6558e762c8e06875c38196b8c73bec9c035c9ecc` |
| benchmarks/omnia_report.py | `80a72c3164cc7bcbf32e8dc7c2141592c292014285412d9d4c8b970155d1afb4` |
| docs/omnia-report.md | `0576c178b9ef1f010ca93433534de32353a6d717f93c66ab016cd12f3b6293fc` |
| Development report.json | `a9f2a035780b0e8c5239fdd6f75292de5f4c91f0d60854fb4a84662124d673b0` |

Before an independent run, complete the [remaining entry checks](release-0.2.0.md#independent-evaluation-entry-conditions).
Record the exact authorized invocation and review the execution path
against development fixtures. Never substitute the development preview for
the blank independent record.
