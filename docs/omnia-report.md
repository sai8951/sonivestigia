# Omnia 0.2.0 · INDEPENDENT · UNRUN

[README](../README.md#documentation) · [Protocol](omnia-evaluation.md) · [Entry checks](release-0.2.0.md#independent-evaluation-entry-conditions)

Complete the entry checks before opening the split. Fill results only after the run.
A numerical verdict alone cannot authorize a release.

## Fixed configuration

```json
{
  "analysis_hz": 22050,
  "api": "omnia.analyze",
  "beds": [
    "quiet",
    "20",
    "10"
  ],
  "candidate": "43b20e115b41a9822d1c59888b3faff8241d284f",
  "controls": [
    "tone",
    "ramp",
    "noise",
    "filter"
  ],
  "dtype": "<f4",
  "duration_s": 10,
  "excluded": [
    "other splits and derivatives",
    "stress probes",
    "recordings and derivatives",
    "parameter searches"
  ],
  "families": [
    "impulse",
    "burst",
    "decay"
  ],
  "group": "seed",
  "history_hops": 43,
  "hop": 256,
  "limits": {
    "max_control_fp_min": 1,
    "max_median_ms": 12,
    "min_f1": 0.9,
    "min_family_recall": 0.8
  },
  "lock_sha256": "fafdc25b1baa303a1e004f1203c77d6217b33d3ce4a7e081bdfe9b6a75508576",
  "lookahead_hops": 1,
  "match_ms": 25,
  "numpy": "2.5.5",
  "outputs": null,
  "pins": {
    "benchmarks/omnia_evaluate.py": "bd85eab89fafe3cb93c8f9dc856c6b9ae2868a0125f279324559e044a1bce151",
    "benchmarks/omnia_run.py": "ef86126962f9c217a4249b439d62d4cae22a7e801b7ed8e134a78741134482f6",
    "benchmarks/windows.py": "0c91423a7b654fd4ee6f333f0118d0754a93373dda101ec62343ddc46c57028b",
    "docs/omnia-evaluation.md": "b3b4e43ca1cc953b4375d149aa6df79935e4e2cafa67ffcc8f8b9440ff7bf523"
  },
  "platform": "macOS-27.2.1-arm64-arm-64bit-Mach-O",
  "python": "3.13.18",
  "rates": [
    22050,
    44100,
    48000
  ],
  "rise": 512,
  "rng": "PCG64",
  "seeds": [
    100,
    101,
    102,
    103,
    104,
    105,
    106,
    107,
    108,
    109,
    110,
    111,
    112,
    113,
    114,
    115,
    116,
    117,
    118,
    119
  ],
  "spectrum": 1024,
  "split": "independent",
  "starts_per_positive": 18,
  "suppression_hops": 4,
  "threshold_exclusive": 5,
  "ticks_per_second": 7056000,
  "wheel_sha256": "ae31c59c7a652fff7acfc5429fac6897b5fc5a3001d3af627ee0295567ff8daf"
}
```

## Run record

- UTC date, run ID, operator and reviewer — [pending]
- Candidate, installed files, environment and pin verification — [pending]
- Harness revision, configuration and template hashes, exact command — [pending]
- Compatibility, physical, streaming and rehearsal evidence — [pending]
- Source inventory, prior runs, overlap audit and exclusions — [pending]
- Listening deferral and limits on accuracy claims — [pending]
- Authorization reference, scope and date — [pending]

## Evidence after execution

- Input manifest SHA-256 — [pending]
- Prediction SHA-256 — [pending]
- Report digest, log location, interruptions and deviations — [pending]

## Inclusive gates

| Criterion | Cutoff | Counts or matched n | Value | Verdict | Reviewer |
| --- | --- | --- | --- | --- | --- |
| Pooled F1 | ≥ 0.90 | [pending] | [pending] | [pending] | [pending] |
| impulse recall | ≥ 0.80 | [pending] | [pending] | [pending] | [pending] |
| burst recall | ≥ 0.80 | [pending] | [pending] | [pending] | [pending] |
| decay recall | ≥ 0.80 | [pending] | [pending] | [pending] | [pending] |
| Median absolute error | ≤ 12 ms | [pending] | [pending] | [pending] | [pending] |
| Control FP/min | ≤ 1 | [pending] | [pending] | [pending] | [pending] |

## Isolated attacks

| Hz | Kind | Bed | clips | references | tp | fp | fn | precision | recall | f1 | bias_ms | median_ms | p95_ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 22050 | impulse | quiet | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] |
| 22050 | impulse | 20 | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] |
| 22050 | impulse | 10 | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] |
| 22050 | burst | quiet | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] |
| 22050 | burst | 20 | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] |
| 22050 | burst | 10 | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] |
| 22050 | decay | quiet | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] |
| 22050 | decay | 20 | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] |
| 22050 | decay | 10 | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] |
| 44100 | impulse | quiet | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] |
| 44100 | impulse | 20 | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] |
| 44100 | impulse | 10 | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] |
| 44100 | burst | quiet | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] |
| 44100 | burst | 20 | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] |
| 44100 | burst | 10 | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] |
| 44100 | decay | quiet | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] |
| 44100 | decay | 20 | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] |
| 44100 | decay | 10 | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] |
| 48000 | impulse | quiet | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] |
| 48000 | impulse | 20 | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] |
| 48000 | impulse | 10 | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] |
| 48000 | burst | quiet | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] |
| 48000 | burst | 20 | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] |
| 48000 | burst | 10 | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] |
| 48000 | decay | quiet | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] |
| 48000 | decay | 20 | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] |
| 48000 | decay | 10 | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] |
| All | impulse | All | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] |
| All | burst | All | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] |
| All | decay | All | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] |
| All | Pooled | All | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] | [pending] |

## Controls

| Hz | Kind | Bed | clips | seconds | fp | fp_min |
| --- | --- | --- | --- | --- | --- | --- |
| 22050 | tone | negative | [pending] | [pending] | [pending] | [pending] |
| 22050 | ramp | negative | [pending] | [pending] | [pending] | [pending] |
| 22050 | noise | negative | [pending] | [pending] | [pending] | [pending] |
| 22050 | filter | negative | [pending] | [pending] | [pending] | [pending] |
| 44100 | tone | negative | [pending] | [pending] | [pending] | [pending] |
| 44100 | ramp | negative | [pending] | [pending] | [pending] | [pending] |
| 44100 | noise | negative | [pending] | [pending] | [pending] | [pending] |
| 44100 | filter | negative | [pending] | [pending] | [pending] | [pending] |
| 48000 | tone | negative | [pending] | [pending] | [pending] | [pending] |
| 48000 | ramp | negative | [pending] | [pending] | [pending] | [pending] |
| 48000 | noise | negative | [pending] | [pending] | [pending] | [pending] |
| 48000 | filter | negative | [pending] | [pending] | [pending] | [pending] |
| All | tone | All | [pending] | [pending] | [pending] | [pending] |
| All | ramp | All | [pending] | [pending] | [pending] | [pending] |
| All | noise | All | [pending] | [pending] | [pending] | [pending] |
| All | filter | All | [pending] | [pending] | [pending] | [pending] |
| All | Pooled | All | [pending] | [pending] | [pending] | [pending] |

## Review and disposition

Decisions use unrounded values. Decimal measurements are shown to six places.
Bed 20 and 10 denote positive SNR in dB. Bias is the signed median.
Median and p95 use absolute errors on matched attacks only.

- Coverage, failed conditions, timing disagreements and missing values — [pending]
- [Development baseline](omnia-validation.md) comparison — [pending]
- [Low frequencies](omnia-low-frequency.md) and [mixtures](omnia-periodic.md) outside gates — [pending]
- Evidence validity, pass/fail/invalid, reviewer and decision date — [pending]
- Release hold or next review, deviations and split retirement — [pending]
