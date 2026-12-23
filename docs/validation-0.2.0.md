# Sonivestigia 0.2.0 pre-release validation

[← Release checklist](release-0.2.0.md) · [Changelog](../CHANGELOG.md) · [API](omnia-api.md)

The frozen native candidate passed the [independent synthetic evaluation](omnia-independent-result.md)
on 2026-12-23. Its original evidence is [privately preserved](omnia-evidence.md)
and excluded from further development. Release verification uses the
reviewed development fixtures and installed package only.

## Required validation results

| Gate | Evidence | Result |
| --- | --- | --- |
| Physical and numerical behavior | [Preflight energy, padding, gain, frequency, silence and modulation checks](omnia-independent-result.md#p0-preflight-evidence) | Pass |
| Isolated synthetic attacks | 9,716 / 9,720 matches, F1 0.999794, family recalls 1.000000 / 0.998765 / 1.000000, median absolute error 3.628118 ms | Pass |
| Original negative controls | Zero detections in 40 minutes | Pass |
| [Streaming and native/Pyodide parity](#installed-wheel-runtime-checks) | 13 boundary and development fixtures, eight partitions per mode and runtime; exact within-runtime results | Pass |
| [Resources and delivery](#installed-wheel-runtime-checks) | 1, 10 and 60 minute checkpoints, bounded retained buffers, faster than real time | Pass |
| [Upgrade and clean installation](upgrade-0.2.0.md) | Two native pairs, published 0.1.0 baseline and 0.2.0 installed regressions, Pyodide wheel | Pass |

Four +10 dB noise-burst starts were missed. The 25 real recordings were
an [exploratory technical review](omnia-validation.md#exploratory-review-of-25-recordings)
without listener agreement or annotated accuracy. The synthetic accuracy
claim covers the frozen synthetic test conditions. The
[low-frequency](omnia-low-frequency.md) and [periodic-mixture](omnia-periodic.md)
studies report limitations outside those conditions.

## Installed-wheel runtime checks

Repeated the required [existing streaming procedure](omnia-stream.md)
on the installed frozen wheel, SHA-256
`ae31c59c7a652fff7acfc5429fac6897b5fc5a3001d3af627ee0295567ff8daf`.
Hardware is Apple M4 Pro, macOS 27.2.1 arm64. Native CPython 3.13.18 /
NumPy 2.5.5 and Node 24.24.0 / Pyodide 0.28.3 / CPython 3.13.2 /
NumPy 2.2.5. Pyodide installed the wheel from a local file and verified
all 11 package Python members before running the benchmark. Both runtimes
used the fixed seed-7 development replay. No evaluation data were used.

All 26 verification rows (13 fixtures × two modes) passed, including
104 partitioned public streams per runtime. Frame counts, masks, attack
indices, callback order and final flush agreed. The maximum cross-runtime
absolute difference across the 22 dense columns was 2.728484 × 10⁻¹²,
with zero tolerance disagreements. Timestamps use the same frame clock.

The performance measurements use the established warmup, discarded
outputs, fixed histograms and simulated arrival plus work delay. RSS is
process peak memory including the runtime; heap is WebAssembly capacity.
The 1 and 10 minute checkpoints of the hour replay precede the final flush.

| Runtime | Rate / block | Minutes | Elapsed s | Speed × | Peak RSS MiB | WASM heap MiB | p95 delay ms |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Native | 22050 / 256 | 1 | 0.389 | 154.1 | 41.78 | — | 23.30 |
| Pyodide | 22050 / 256 | 1 | 0.808 | 74.2 | 238.42 | 41.56 | 23.39 |
| Native | 48000 / 480 | 1 | 0.517 | 116.2 | 44.14 | — | 33.09 |
| Pyodide | 48000 / 480 | 1 | 1.061 | 56.6 | 238.53 | 41.56 | 33.19 |
| Native | 22050 / 2048 | 1 | 0.080 | 747.7 | 44.98 | — | 104.61 |
| Native | 22050 / 2048 | 10 | 0.769 | 780.1 | 46.30 | — | 104.60 |
| Native | 22050 / 2048 | 60 | 4.616 | 780.0 | 49.97 | — | 104.60 |
| Pyodide | 22050 / 2048 | 1 | 0.166 | 362.4 | 239.94 | 41.56 | 104.73 |
| Pyodide | 22050 / 2048 | 10 | 1.537 | 390.3 | 240.50 | 41.56 | 104.71 |
| Pyodide | 22050 / 2048 | 60 | 9.017 | 399.3 | 240.64 | 41.56 | 104.71 |

Both hour runs delivered 310,079 frames and 7,267 attacks. The largest
retained PCM buffers in the 256-, 480- and 2,048-sample runs were 1,016,
1,023 and 800 samples, respectively; score history was at most 43 rises.
The measured RSS changes include allocator and runtime overhead. Delivery
delay depends on caller block size and excludes live capture and scheduling.

Local runtime records are retained outside Git. Representative SHA-256 values:

| Record | SHA-256 |
| --- | --- |
| Native verification | `65e17c622df316ce2aaa6d0a6e0d5a367524e8a06efb4ea797a2236b7c7ecc2c` |
| Pyodide verification | `883f5659e935573867787e5a51f3560c7fb88e51145a5485295ce6f757d994b4` |
| Comparison | `5f512c7ada4f2fa07d056985fecdb0c32e0e55a07efdda7b98fea929de8c1d34` |
| Native hour replay | `539f4531c483560179c34388c44998153786295853729a323d40f24716d4c9aa` |
| Pyodide hour replay | `481d0eec4149ad79cbc17d75f4bcb8240019eb936393afc0f85eba55b85242ff` |

## Final package and CI review

The pre-merge package review builds the wheel from the sdist in a clean
source copy, audits metadata, version, license, all package members,
README description and the changelog, runs strict Twine checks, and
tests installed artifacts. All 11 Python package members must be
byte-identical to the evaluated wheel. Build manifests and exact file
hashes remain with the local candidate outside Git. The versioned README
links are checked against the intended v0.2.0 tree; they resolve publicly
after the approved tag exists.

The [six-job GitHub Actions matrix](https://github.com/sai8951/sonivestigia/actions/workflows/ci.yml?query=branch%3Adev%2Fv020)
provides the authoritative pre-merge status for the exact pushed revision.
The final main SHA must pass the same matrix and manual prepare workflow
after merge approval, followed by separate publication approval. The
[publishing procedure](publishing.md) binds the approved artifact hashes
to that main SHA. Pre-merge local artifacts are rehearsal artifacts.
