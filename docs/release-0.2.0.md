# Sonivestigia 0.2.0 release readiness and upgrade guide

[← README](../README.md#documentation) · [Functional scope](omnia-scope.md) · [Omnia API](omnia-api.md)

**Status — hold publication.** This is a development review at
[7e4be59](https://github.com/sai8951/sonivestigia/commit/7e4be59ece5ca952c7cfd0a99f3ab21c04251546).
The current scope is sufficient. Keep the existing attack decision.
Version metadata still reads 0.1.0. No final candidate, independent
evaluation or production upgrade test is claimed here.

| Priority | Next decision | Completion evidence |
| --- | --- | --- |
| P0 · before independent evaluation | Freeze the product contract, review development evidence and lock the evaluation protocol | Reviewed candidate identity and protocol, explicit approval to evaluate |
| P1 · before release approval | Evaluate once, verify upgrades, packaging, runtime and documentation | Reviewed results and a green final commit with traceable artifacts |
| P2 · after explicit release approval | Tag, publish and verify the approved files | Matching hashes and a working clean PyPI install |
| Separate research | Explore additional descriptors or detectors | No dependency on the 0.2.0 release path |

P0 and P1 are both required. A missing result keeps the release on hold.
A check below records what was observed on the development revision.
Repeat artifact-dependent checks on the actual candidate.

## Upgrade from 0.1.0

**Core** keeps the same constants and `Resampler(rate, target=22050)`.
Call `push(samples, final=True)` on the last block as before.

**Existing Mono callers can keep their imports, arguments and callbacks.**
Use the same code with either version. The example accepts an existing
one-dimensional PCM array and its input rate.

```python
from sonivestigia.mono import analyze, detect_events

def analyze_voice(pcm, rate):
    features = analyze(pcm, sample_rate=rate)
    return features, detect_events(features)
```

Continue to use `Analyzer(rate=...)` or `EventStream(rate=...)` for Mono
streams. The [original example](../examples/mono.py) is unchanged.
Omnia is an optional separate import. Use `from sonivestigia import omnia`
alongside existing Mono imports to avoid shadowing `analyze`.
Omnia's Stream takes `sample_rate` and a required `on_frames` callback.
It does not provide Mono vocal events. A version or wheel hash pin must
be updated deliberately once the new release is available. A bundled
browser runtime needs the new wheel only to use the new release.

### Compatibility evidence already collected

- [x] Compared tag `v0.1.0` (1f5c31d485d207800924e862cad6c63582366a3a)
  to the reviewed revision. All existing package files are byte-identical.
  The only additions under src are Omnia's initializer and analysis module.
  The local 0.1.0 wheel matched its local manifest and all nine Python
  members matched the current source. Wheel SHA-256 was
  `34c68c9f97b6fd1801ee764a0cb9fd31143e06871d7d944c4e6be688de566858`.
  This check did not authenticate that file against the PyPI registry.
- [x] Compared Core and Mono exports, constants, callable signatures,
  constructors and public push/finish signatures in separate processes
  importing the tag source, local wheel and development source. No changes.
  The [Core and Mono API](api.md) still applies. Python ≥3.10 and
  NumPy ≥1.23 remain the requirements. No added runtime dependencies.
- [x] Native Python 3.13.18, NumPy 2.5.5. Compared a four-second float32
  signal with one second each of 220 Hz, silence, 330 Hz and Gaussian
  noise (tone amplitudes .2 and .14, noise SD .02, generator seed 7).
  At 22,050, 44,100 and 48,000 Hz, exercise 479- and 8,192-sample blocks,
  with whisper off and on. Compare resampled PCM, batch features and
  events, cleaned pitch and unpitched masks, debug Analyzer results and
  raw callbacks, EventStream features, contours, events and callback order.
  Array dtype, shape and byte digests plus scalar values matched across
  all three imports. The original Mono example printed identical output
  for the local wheel and development source.
- [x] Native source tests passed separately for 91 existing tests and
  30 Omnia tests. Mono regression protects compatibility. It does not
  measure Omnia accuracy. No inference of bitwise equivalence across
  different NumPy versions or devices follows from these comparisons.

### P1 upgrade rehearsal still required

- [ ] In clean environments outside the repository, install the published
  0.1.0, save its import paths, versions and the above fixture outputs.
  Keep Python and NumPy fixed. Upgrade in place to the reviewed 0.2.0 wheel.
  Restart Python, check the installed version and imports, run pip check,
  run unchanged Mono client code and compare the same results. Repeat
  on the minimum supported pair and a current pair. Investigate any drift.
- [ ] Also install 0.2.0 alone in a second environment. Verify public
  imports, both examples, callback contracts and the absence of a source
  checkout on the import path. Check the wheel inside Pyodide. The
  existing Node source harness alone cannot establish wheel compatibility.

## P0 · lock what will be evaluated

### Interface and responsibilities

- [x] Reviewed [Omnia's public surface](omnia-api.md#select-outputs).
  Batch accepts samples, input sample_rate (default 22,050) and optional
  outputs. Streaming accepts sample_rate, required on_frames and optional
  outputs. Push sizes are caller-controlled. The analysis clock, spectral
  bands, windows, power floor and attack parameters are fixed.
- [x] Current selectable names are `level`, `band_power`, `band_share`,
  `centroid_hz`, `flatness`, `change`, `rise_db`, `score` and
  `attack_frames`. None selects all. A name or nonempty collection selects
  a subset. Unrequested fields are None. Frames carry first, count and
  sample_rate. time_s and attack_times_s are computed properties. This
  inventory describes the interface. Release scope is defined by behavior.
- [ ] Freeze the source revision and defaults. Record the 22,050 Hz clock,
  256-sample hop, 1,024-sample spectrum, 512-sample rise window, 43-hop
  history, strict score > 5, one-hop lookahead and four suppressed hops.
  Recheck all-versus-selected results, invalid inputs and missing values.

| Stage | Responsible party |
| --- | --- |
| Read a file or microphone, choose or mix channels, scale integer samples, handle gain and optional preprocessing | Caller. Supply finite one-dimensional PCM with a fixed positive integer input rate. Record any processing. |
| Convert the sample rate, align frames, measure the signal and deliver selected outputs | Sonivestigia. Core shares the clock and resampler. Mono and Omnia define their own measurements. |
| Decide which signals matter, separate sources, suppress sounds, group peaks, infer meaning or render results | Downstream application. No source identity, calibrated sound pressure or application decision follows from the API. |

### Evidence and user-facing limits

- [x] [Development checks](omnia-validation.md) reproduced the synthetic
  baseline and streaming behavior. The [window study](omnia-windows.md)
  and [streaming study](omnia-stream.md) explain the current configuration.
  These results do not replace an independent evaluation.
- [x] Add examples and [interpretation guidance](omnia-api.md#interpret-attacks).
  Explain that level is gain-dependent, score is relative and attack
  counts are neither source counts nor stop labels. Quiet rises can
  trigger. Loud sustained sounds may have no peaks. The first peak can
  suppress a stronger one within about 46 ms. Frame times may be early.
  The 23.22 ms right context is only one component of delivery delay.
- [ ] Review the actual README and package description with a first-time
  reader. Confirm that [low-frequency](omnia-low-frequency.md) and
  [periodic mixture](omnia-periodic.md) failures are visible. Changes in
  power can arise from window placement on a steady waveform. Do not
  promise immunity to background sounds, onset counts or source offsets.
- [ ] Account for the [planned exploratory review](omnia.md#2-measure-detection-and-explore-real-recordings).
  Check permissions and coverage of at least three independent recordings
  each of rain, friction, breath and claps, with two independent listeners,
  agreement within ±25 ms and ambiguous cases reported separately.
  The eight earlier exploratory recordings do not establish that coverage.
  An occupied room is a mixture. Keep all private recordings and derivatives
  out of Git, packages and independent evaluation. Complete the review
  or explicitly document a scope decision before evaluating. Do not
  silently mark it complete or treat listening notes as ground truth.

### Independent evaluation entry conditions

- [x] Implement the [development runner](../benchmarks/omnia_evaluate.py) and
  [reproduce the development results](omnia-rehearsal.md) on seeds 0–19.
- [x] [Review the development scorer and entry conditions](omnia-rehearsal.md#p0-runner-review-and-entry-decision).
  Independent evaluation remains on hold.
- [x] [Reject inconsistent manifests and predictions](omnia-rehearsal.md#integrity-retest),
  retain failure evidence and repeat the clean rehearsal, six malformed-record
  probes and isolated failures of each scoring criterion.
- [ ] Freeze generator, scorer, candidate wheel, environment, manifest schema,
  exclusions and reporting template. Review the independent configuration
  using development fixtures only. Keep parameter search disabled.
- [x] Fix the [independent evaluation protocol](omnia-evaluation.md).
  Preserve the seed-dependent frequency and phase shift. Record the
  full population, rounding, edge policy, grouping, scoring and verdicts.
  Candidate review and authorization remain open.
- [ ] Reserve seeds 100–119 per condition. Exclude seeds 0–19, stress
  probes, all earlier recordings and variants of development sources.
  Verify separation by source/session and manifest, not filenames alone.
  No reserved input was read or generated for this review.
- [ ] Obtain explicit approval for the independent run. Generate and
  hash the frozen inputs only at that stage. Record results once, including
  failures. No tuning on those results. If tuning resumes, retire that
  split and reserve fresh independent data. Document any rerun and cause.

## P1 · release decision on the frozen candidate

Use the [measurement and detection plan](omnia.md#validation-design).
The [independent protocol](omnia-evaluation.md) fixes attack and control gates.
The other rows are separate release requirements.
Report sample counts, rate, family, SNR, signed timing bias, absolute
median and p95, precision, recall, F1 and false alarms per minute.
Preserve per-condition failures even when pooled results pass.

| Gate | Required evidence |
| --- | --- |
| Numerical behavior | All applicable [physical checks](omnia.md#1-verify-physical-and-numerical-behavior) pass, including silence masks, edge handling, energy, gain, centroid and modulation. Account explicitly for any missing fixture. |
| Isolated attacks | Pooled F1 ≥ 0.90, recall ≥ 0.80 **for each family**, pooled median absolute error ≤ 12 ms. Match one-to-one within ±25 ms, maximize matches then minimize absolute error. Duplicates are false positives. Timing uses matched attacks only. |
| Negative controls | ≤ 1 false positive per minute pooled over the original tone, slow ramp, stationary noise and smooth sweep controls. Verify what the synthetic filter sweep generates. Report rates by control and duration. |
| Streaming | Identical within-runtime indices, masks and attacks for whole, single-sample, 255/256/257, random and boundary splits, with ordered callbacks and correct flush. Compare finite arrays at rtol 1e−5 and atol 1e−7. |
| Native and Pyodide | Matching frame counts, masks and attack counts, finite values within the same tolerances, timestamps within one hop. Investigate every threshold disagreement. |
| Performance | On named hardware replay 1, 10 and 60 minutes with discarded outputs, bounded retained state and processing faster than real time in both runtimes after warmup. Report peak memory, speed and p95 delivery delay with block sizes and buffering assumptions. |
| Compatibility and packaging | Upgrade rehearsal above, Mono regressions, full Omnia suite and verified installation of reviewed artifacts on supported environments. |

The negative-control threshold has a defined population. The later
low-frequency stress suite already demonstrates high rates outside it.
Report it alongside the original suite. Any broader claim requires a
revised protocol and an explicit decision **before** opening the split.
If a required gate fails or the evidence is incomplete, hold the release
and record the reason. Do not change a threshold after seeing the result.

### Candidate and artifact checklist

- [ ] Prepare 0.2.0 release notes, compatibility notes and validation
  report. Update pyproject.toml and CITATION.cff together. Replace branch
  URLs and development-only installation text in the README and Omnia
  guide with stable release links and installation instructions at release
  time. Check examples and links from the rendered PyPI description.
- [ ] Use [publishing.md](publishing.md) with 0.2.0 paths and tag.
  Its 0.1.0 examples and the [Phase 1 review](release.md) describe the
  earlier release. Review licensing, notices, included benchmarks and
  package contents. Build the wheel from the sdist, run the release
  audit and strict Twine checks. Exclude private files and local results.
- [ ] In the final release commit, update the [Phase 2 roadmap](roadmap.md)
  through `Python package distribution` for verified 0.2.0 deliverables.
  Check distribution with the reviewed release artifacts and link the
  versioned package. Keep deferred Phase 2 research open. Verify the
  rendered checkboxes and package link again after publication.
- [ ] Confirm all six [CI jobs](../.github/workflows/ci.yml) on the exact
  final main SHA, including Python 3.10 / NumPy 1.23.0. Both workflows
  run pytest, the Mono example and Mono accuracy script. Also run the
  Omnia example and confirm the Omnia validation results on the reviewed
  package. Neither a green push nor a development benchmark publishes it.
- [ ] Run manual prepare on main. Review the exact artifact, SHA, run ID,
  two file digests and approval checksum. Confirm the evaluated package
  code and configuration match the release candidate. Document any
  documentation-only differences. Revalidate changes affecting behavior.

## P2 · authorized publication and verification

- [ ] After release approval, tag the reviewed SHA as v0.2.0 and manually
  publish the approved files via the existing tag workflow. Verify both
  published hashes and a clean exact-version install outside the checkout.
  Run pip check, both examples and the unchanged Mono client. Record the
  release link and actual results. Investigate partial uploads before retrying.

## Separate research

[Periodicity, recurrence, prediction error, signed level changes and
offsets](omnia-descriptors.md) are future work. Their implementation,
comparative experiments and API choices have no place on the critical
path for 0.2.0. A reproducible defect in the current contract still needs
triage before release.
