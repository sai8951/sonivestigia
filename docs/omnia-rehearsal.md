# Omnia 0.2.0 evaluation runner rehearsal

[← README · Documentation](../README.md#documentation) · [Protocol](omnia-evaluation.md) · [Release checklist](release-0.2.0.md)

**Development only.** The [runner](../benchmarks/omnia_evaluate.py)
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
audit source overlap, resolve the listening review and complete every
[entry condition](omnia-evaluation.md#p0--permission-to-start).
This rehearsal supplies no independent release verdict.
