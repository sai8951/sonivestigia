# Omnia 0.2.0 · INDEPENDENT · PASS

[README](../README.md#documentation) · [Protocol](omnia-evaluation.md) · [Entry checks](release-0.2.0.md#independent-evaluation-entry-conditions)

**Completed 2026-12-23 UTC.** The frozen synthetic attack and control
evaluation passed in one authorized run. Publication remains on hold
pending the remaining P1 requirements and release approval.

This reviewed report preserves every numerical row from the archived
machine-rendered report. The [execution procedure](omnia-run.md),
[frozen blank report](omnia-report.md) and [source inventory](omnia-separation.md)
are retained as pre-run evidence.

The [research evidence archive](omnia-evidence.md) preserves the original
PCM, ground truth and run artifacts. Its restoration and all content
hashes have been verified. The archive is private and the population is
excluded from further development and tuning.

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

- Run `independent-v1` began at 2026-12-23 10:43:18.579621 UTC and completed
  at 10:43:37 UTC with exit 0. Codex operated the run and reviewed the
  evidence. The project maintainer explicitly authorized the run.
- Candidate 43b20e115b41a9822d1c59888b3faff8241d284f, Apple M4 Pro,
  macOS 27.2.1 arm64, native CPython 3.13.18, NumPy 2.5.5, PCG64.
  Verified interpreter and candidate wheel SHA-256, all eight locked
  dependency versions, 11 installed Python members equal to the wheel,
  and clean pip check. The frozen wheel was imported from its virtual
  environment. The lockfile is archived with preflight evidence.
- Clean harness revision `354ec3cfd97dc5121acec172ebdffdacb026e489`
  matched fetched `origin/dev/v020`. All generator, scorer, runner,
  reporter and protocol hashes matched the [reviewed invocation](omnia-run.md#frozen-independent-invocation).
  The exact command below and configuration, template and inventory hashes
  were recorded before generation.
- Core/Mono package sources matched v0.1.0. All 153 installed-wheel tests
  passed before generation. The physical probes and native stream replay
  passed, and the prior Pyodide outputs agreed (see preflight below).
  The development rehearsal report reproduced exactly from its records.
- Source and session lineage were reviewed in the [separation audit](omnia-separation.md).
  The maintainer confirmed no unrecorded external runs. The new manifest
  passed all grid and provenance checks and was disjoint from the retained
  development manifest before scoring. Details below.
- The [two-listener study deferral](omnia-validation.md#exploratory-review-of-25-recordings)
  remains in force. Accuracy claims apply only to the specified synthetic
  population. All recording and stress inputs and their derivatives are excluded.
- Explicit authorization was recorded at 2026-12-23 10:43:12.882601 UTC
  in `approval-v1.json`, citing the maintainer's instruction in the
  conversation (「独立評価の実行を正式に承認します。」). Authorization covered
  the reviewed independent invocation and frozen protocol, with changes
  based on the results prohibited. Merge to main and release were deferred.

The authorized command ran from the repository root exactly once.

```sh
env -u PYTHONPATH PYTHONNOUSERSITE=1 PYTHONHASHSEED=0 \
  OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 \
  dist/p0-020/env/bin/python -B -m benchmarks.omnia_run \
  --independent --candidate dist/p0-020 \
  --authorization dist/p0-020/approval-v1.json \
  dist/p0-020/independent-v1 > dist/p0-020/independent-v1.log 2>&1
```

### P0 preflight evidence

Before generation, the dated authorization record bound the actual
reviewed configuration, template and inventory hashes, and archived the
following completed checks. The evidence review and execution used only
the specified development fixtures until the independent invocation.

| Check | Evidence |
| --- | --- |
| Candidate and numerical environment | Configuration and wheel matched all reviewed pins, interpreter `a1252d269b1f3f2a60331194e5344ebb994a667afde0c29d3ad0da539717b9d4`, lock and installed files verified, pip check clean. |
| Compatibility and physical checks | 153 tests passed against the installed wheel. Silence/floor, centroid and all eight bands, chirp conservation and direct DFT including padded frames, .5/2 gain scaling, tone/noise centroid and flatness, and amplitude modulation passed. The strongest level modulation was 4.017857 Hz. |
| Streaming | 26 native verification records from 13 development fixtures × two modes with eight partitions each agreed with the saved Pyodide evidence including frame counts, masks and attack indices; maximum cross-runtime absolute difference 2.728484 × 10⁻¹², zero mismatches at the fixed tolerances. The final wheel-in-Pyodide check remains P1. |
| Scoring and runner | Recalculated the archived 780-clip development report, reproduced rendered bytes, passed matching, integrity, authorization, and contamination rejection tests. Public batch API uses all outputs and original input rate. |
| Exclusion and claims | Exclusion inventory, original development manifest and listener-study deferral reviewed. All development and exploratory sources excluded. |
| Permission | Explicit maintainer approval recorded before starting `independent-v1`. |

Preflight files are local under `dist/p0-020/independent-v1-preflight/`.
The dated approval record contains their SHA-256 values, including the
physical-probe script and PCM fixture hashes in its log.

| Evidence file | SHA-256 |
| --- | --- |
| deps.lock | `fafdc25b1baa303a1e004f1203c77d6217b33d3ce4a7e081bdfe9b6a75508576` |
| tests.log | `446bcb1cb87ed8a19211ce170b2186bbca70acaa6b222e7a5c6349c7db6e5823` |
| physical.py | `56c3e50f0c5be8e4f74f95c29edeae15dc9e8059517443c879f951d1e9179a7b` |
| physical.log | `7f7879432c18b132fa70fb63d515bc70a0c0f868764f8a950bfdf0b42d2766ca` |
| native-stream.jsonl | `65e17c622df316ce2aaa6d0a6e0d5a367524e8a06efb4ea797a2236b7c7ecc2c` |
| stream-compare.log | `5f512c7ada4f2fa07d056985fecdb0c32e0e55a07efdda7b98fea929de8c1d34` |
| results/omnia-wasm (previous development evidence) | `b4686f25dbaa1cf9fd8ce97632c1f3b4857fcb23505c45d3faba37f5f791161f` |
| development-report.md | `cec23861df04d15352f11ac337de4a7b88cf38d216889161977c6843f0f116b9` |

### Separation before scoring and archive verification

The input manifest contains exactly 780 keys for seeds 100–119, 20
groups of 39 related clips apiece. There are 540 positive clips with
9,720 scheduled starts and 240 controls with 2,400 seconds of exposure.
All manifest fields passed the frozen validator, including durations,
reference spacing, edge and hop policy, generator hash and 780 distinct
PCM digests. Independent and development key, group and PCM SHA-256
intersections are respectively **0, 0 and 0**. The run record saved
`separation = disjoint` and the manifest digest before analysis.

After execution, a readback verified every archived PCM entry against
its recorded hash and the exact 1,187,160,000-byte stream length. The
saved predictions were reconciled against the manifest. Recalculation
from the saved prediction records reproduced the full report and all
39 cell rows, without another analyzer invocation or input generation.

## Evidence after execution

- Input manifest SHA-256 — 1ed23c2b23487ca08e39547ffde58470bb5fef23d9810de594e592d128341ee4
- Prediction SHA-256 — 8479444c05a057b66b34f8e117532bbec37464e09bf0ca101c90a60386d465ed
- Report SHA-256 — `2fd2204c54bd058484bcdc7bb9c5b56f55e1a9bf004eaab1e604880236e15320`
- Log and artifacts are local under `dist/p0-020/`. The invocation
  completed normally; no interruptions, deviations, reruns, exclusions
  of individual clips or changes to analysis, parameters, criteria or
  inputs occurred.

| Archived artifact path relative to `dist/p0-020/` | SHA-256 |
| --- | --- |
| approval-v1.json | `db29ee7f7982065c5b020957aa94355446a42cb4af726b0f44037e45166aac7d` |
| independent-v1.log | `9aa50993c61960e29b017464648f12cc49246dd819d2a20fd9acc3138839475b` |
| independent-v1/run-record.json | `a1871c9317668e6b218fa7492d7967ab7acef5354304b771d29da9d1cb3d8725` |
| independent-v1/configuration.json | `2ac3a6307e9db20ba6d5b9155d0845f194cfeac25d2635cb1ef593e1e0cc3dca` |
| independent-v1/source-inventory.md | `371fbf061565d834e5e28d5444d02a78f17d6bba8d7aa5418bfd0a999ec4b7dc` |
| independent-v1/blank-report.md | `e9c1f457ac7fefb3dac4f8dda277e52cc791847a6d72b8be36d0dcfcf13a8b76` |
| independent-v1/excluded-development.json | `0e8709d2ace5b4aa93b783cb60dd6a1670748e22d1dad341c04d9ac2458b29ed` |
| independent-v1/data/inputs.pcm | `10504d32407eb21d4809a7fd32945b0eba0c2b33f849f998647af016a2753141` |
| independent-v1/data/manifest.json | `1ed23c2b23487ca08e39547ffde58470bb5fef23d9810de594e592d128341ee4` |
| independent-v1/data/predictions.json | `8479444c05a057b66b34f8e117532bbec37464e09bf0ca101c90a60386d465ed` |
| independent-v1/data/report.json | `2fd2204c54bd058484bcdc7bb9c5b56f55e1a9bf004eaab1e604880236e15320` |
| independent-v1/report.md (untouched machine-rendered report) | `75286d5f84757da1fa0baef3a3be51b94c453a74173a532df4f66e4a5cb73e35` |

## Inclusive gates

| Criterion | Cutoff | Counts or matched n | Value | Verdict | Reviewer |
| --- | --- | --- | --- | --- | --- |
| Pooled F1 | ≥ 0.90 | 19432/19436 | 0.999794 | pass | Codex |
| impulse recall | ≥ 0.80 | 3240/3240 | 1.000000 | pass | Codex |
| burst recall | ≥ 0.80 | 3236/3240 | 0.998765 | pass | Codex |
| decay recall | ≥ 0.80 | 3240/3240 | 1.000000 | pass | Codex |
| Median absolute error | ≤ 12 ms | 9716 | 3.628118 | pass | Codex |
| Control FP/min | ≤ 1 | 0 / 40 min | 0.000000 | pass | Codex |

## Isolated attacks

| Hz | Kind | Bed | clips | references | tp | fp | fn | precision | recall | f1 | bias_ms | median_ms | p95_ms |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 22050 | impulse | quiet | 20 | 360 | 360 | 0 | 0 | 1.000000 | 1.000000 | 1.000000 | -5.532880 | 5.532880 | 10.566893 |
| 22050 | impulse | 20 | 20 | 360 | 360 | 0 | 0 | 1.000000 | 1.000000 | 1.000000 | -2.698413 | 2.947846 | 7.804989 |
| 22050 | impulse | 10 | 20 | 360 | 360 | 0 | 0 | 1.000000 | 1.000000 | 1.000000 | -1.723356 | 2.947846 | 6.938776 |
| 22050 | burst | quiet | 20 | 360 | 360 | 0 | 0 | 1.000000 | 1.000000 | 1.000000 | -3.446712 | 3.446712 | 8.891156 |
| 22050 | burst | 20 | 20 | 360 | 360 | 0 | 0 | 1.000000 | 1.000000 | 1.000000 | 4.331066 | 4.331066 | 9.390023 |
| 22050 | burst | 10 | 20 | 360 | 358 | 0 | 2 | 1.000000 | 0.994444 | 0.997214 | 6.439909 | 6.439909 | 11.836735 |
| 22050 | decay | quiet | 20 | 360 | 360 | 0 | 0 | 1.000000 | 1.000000 | 1.000000 | -5.419501 | 5.419501 | 10.566893 |
| 22050 | decay | 20 | 20 | 360 | 360 | 0 | 0 | 1.000000 | 1.000000 | 1.000000 | 0.272109 | 2.947846 | 5.487528 |
| 22050 | decay | 10 | 20 | 360 | 360 | 0 | 0 | 1.000000 | 1.000000 | 1.000000 | 1.587302 | 2.947846 | 6.850340 |
| 44100 | impulse | quiet | 20 | 360 | 360 | 0 | 0 | 1.000000 | 1.000000 | 1.000000 | -5.419501 | 5.419501 | 10.566893 |
| 44100 | impulse | 20 | 20 | 360 | 360 | 0 | 0 | 1.000000 | 1.000000 | 1.000000 | -2.721088 | 2.925170 | 7.891156 |
| 44100 | impulse | 10 | 20 | 360 | 360 | 0 | 0 | 1.000000 | 1.000000 | 1.000000 | -1.757370 | 2.925170 | 6.962585 |
| 44100 | burst | quiet | 20 | 360 | 360 | 0 | 0 | 1.000000 | 1.000000 | 1.000000 | -3.424036 | 3.424036 | 8.820862 |
| 44100 | burst | 20 | 20 | 360 | 360 | 0 | 0 | 1.000000 | 1.000000 | 1.000000 | 4.240363 | 4.240363 | 9.277778 |
| 44100 | burst | 10 | 20 | 360 | 359 | 0 | 1 | 1.000000 | 0.997222 | 0.998609 | 6.439909 | 6.439909 | 11.839002 |
| 44100 | decay | quiet | 20 | 360 | 360 | 0 | 0 | 1.000000 | 1.000000 | 1.000000 | -5.419501 | 5.419501 | 10.566893 |
| 44100 | decay | 20 | 20 | 360 | 360 | 0 | 0 | 1.000000 | 1.000000 | 1.000000 | -0.147392 | 2.925170 | 5.604308 |
| 44100 | decay | 10 | 20 | 360 | 360 | 0 | 0 | 1.000000 | 1.000000 | 1.000000 | 1.031746 | 2.925170 | 6.079365 |
| 48000 | impulse | quiet | 20 | 360 | 360 | 0 | 0 | 1.000000 | 1.000000 | 1.000000 | -5.410573 | 5.410573 | 10.559247 |
| 48000 | impulse | 20 | 20 | 360 | 360 | 0 | 0 | 1.000000 | 1.000000 | 1.000000 | -2.656179 | 2.934453 | 7.754734 |
| 48000 | impulse | 10 | 20 | 360 | 360 | 0 | 0 | 1.000000 | 1.000000 | 1.000000 | -1.726120 | 2.934453 | 6.936005 |
| 48000 | burst | quiet | 20 | 360 | 360 | 0 | 0 | 1.000000 | 1.000000 | 1.000000 | -3.421131 | 3.421131 | 8.805074 |
| 48000 | burst | 20 | 20 | 360 | 360 | 0 | 0 | 1.000000 | 1.000000 | 1.000000 | 4.399235 | 4.399235 | 9.592786 |
| 48000 | burst | 10 | 20 | 360 | 359 | 0 | 1 | 1.000000 | 0.997222 | 0.998609 | 6.225624 | 6.225624 | 11.705655 |
| 48000 | decay | quiet | 20 | 360 | 360 | 0 | 0 | 1.000000 | 1.000000 | 1.000000 | -5.410573 | 5.410573 | 10.559247 |
| 48000 | decay | 20 | 20 | 360 | 360 | 0 | 0 | 1.000000 | 1.000000 | 1.000000 | -0.150581 | 2.934453 | 5.597980 |
| 48000 | decay | 10 | 20 | 360 | 360 | 0 | 0 | 1.000000 | 1.000000 | 1.000000 | 1.019062 | 2.934453 | 6.066376 |
| All | impulse | All | 180 | 3240 | 3240 | 0 | 0 | 1.000000 | 1.000000 | 1.000000 | -3.219955 | 3.314059 | 9.297052 |
| All | burst | All | 180 | 3240 | 3236 | 0 | 4 | 1.000000 | 0.998765 | 0.999382 | 2.539683 | 4.716553 | 10.444019 |
| All | decay | All | 180 | 3240 | 3240 | 0 | 0 | 1.000000 | 1.000000 | 1.000000 | -1.405896 | 3.310658 | 9.262209 |
| All | Pooled | All | 540 | 9720 | 9716 | 0 | 4 | 1.000000 | 0.999588 | 0.999794 | -0.861678 | 3.628118 | 9.819303 |

## Controls

| Hz | Kind | Bed | clips | seconds | fp | fp_min |
| --- | --- | --- | --- | --- | --- | --- |
| 22050 | tone | negative | 20 | 200 | 0 | 0.000000 |
| 22050 | ramp | negative | 20 | 200 | 0 | 0.000000 |
| 22050 | noise | negative | 20 | 200 | 0 | 0.000000 |
| 22050 | filter | negative | 20 | 200 | 0 | 0.000000 |
| 44100 | tone | negative | 20 | 200 | 0 | 0.000000 |
| 44100 | ramp | negative | 20 | 200 | 0 | 0.000000 |
| 44100 | noise | negative | 20 | 200 | 0 | 0.000000 |
| 44100 | filter | negative | 20 | 200 | 0 | 0.000000 |
| 48000 | tone | negative | 20 | 200 | 0 | 0.000000 |
| 48000 | ramp | negative | 20 | 200 | 0 | 0.000000 |
| 48000 | noise | negative | 20 | 200 | 0 | 0.000000 |
| 48000 | filter | negative | 20 | 200 | 0 | 0.000000 |
| All | tone | All | 60 | 600 | 0 | 0.000000 |
| All | ramp | All | 60 | 600 | 0 | 0.000000 |
| All | noise | All | 60 | 600 | 0 | 0.000000 |
| All | filter | All | 60 | 600 | 0 | 0.000000 |
| All | Pooled | All | 240 | 2400 | 0 | 0.000000 |

## Review and disposition

Decisions use unrounded values. Decimal measurements are shown to six places.
Bed 20 and 10 denote positive SNR in dB. Bias is the signed median.
Median and p95 use absolute errors on matched attacks only.

### Coverage and misses

All 780 clips and required metrics are present. There were 9,716 matched
starts, zero extra positive detections and four missed starts. All four
misses occurred in the +10 dB noise-burst condition, across all three
rates. Matched errors ranged in absolute value up to 13.197279 ms, within
the 25 ms matching tolerance. The average of the two central absolute
errors was 3.628118 ms. The median gate applies to the pooled median.
The four missed references are retained below from the prediction record.

| Input rate (Hz) | Seed | Family | Bed (dB) | Reference index (zero-based) | Input start sample |
| --- | --- | --- | --- | --- | --- |
| 22050 | 111 | burst | 10 | 0 | 12805 |
| 22050 | 112 | burst | 10 | 4 | 56567 |
| 44100 | 107 | burst | 10 | 12 | 289221 |
| 48000 | 106 | burst | 10 | 12 | 323761 |

### Comparison with development and exploratory results

| Metric | Development seeds 0–19 | Independent seeds 100–119 |
| --- | ---: | ---: |
| Matched / reference starts | 9718 / 9720 | 9716 / 9720 |
| Positive extra / missed | 6 / 2 | 0 / 4 |
| Pooled F1 | 0.999589 | 0.999794 |
| Median signed bias (ms) | -0.997732 | -0.861678 |
| Median absolute error (ms) | 3.759779 | 3.628118 |
| p95 absolute error (ms) | 9.847066 | 9.819303 |
| Control FP/min | 0.05 | 0.00 |

The [development baseline](omnia-validation.md) and independent population
share fixture families and generator structure. The independent tone and
ramp intentionally shift from 220–239 Hz to 320–339 Hz and also change
phase, as specified before evaluation. The observed differences therefore
combine RNG realization and control frequency/phase changes; the populations
remain separately reported. Twenty seed groups form the independent population.

The broader [low-frequency stress study](omnia-low-frequency.md#frequency-amplitude-and-phase)
observed 256.56 detections/minute over its 1–60 Hz steady-tone grid at
amplitude .05, and the [periodic mixture study](omnia-periodic.md#synthetic-backgrounds)
reported 399.53 detections/minute across its background-only grid on the
baseline detector. Those deliberately difficult populations remain outside
the four frozen controls and independent denominators. Accuracy on real
recordings, perceptual events, weak simultaneous sources and those
stress conditions remains outside the passing claim.

### Decision

Valid **PASS**, reviewed by Codex on 2026-12-23 UTC. All four protocol
gates, including separate recall for all three families, passed. The
independent population has now been opened and scored once. Preserve
these inputs and the original results. No evaluation-driven tuning,
criteria changes or rescoring of the audio is authorized. The pass
permits continuing the P1 release review, including upgrade, runtime,
resource and artifact checks, with publication still on hold. The
maintainer's approval covers the independent evaluation and its record
on `dev/v020`; merge to main and release remain deferred.
