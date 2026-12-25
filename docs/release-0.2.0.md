# Sonivestigia 0.2.0 release readiness and upgrade guide

[← README](../README.md#documentation) · [Functional scope](omnia-scope.md) · [Omnia API](omnia-api.md)

**Status — released and verified.** Sonivestigia 0.2.0 was
[published on PyPI](https://pypi.org/project/sonivestigia/0.2.0/)
on 2026-12-23 following maintainer approval.

The [native evaluation candidate](#native-evaluation-candidate)
was frozen at 0.2.0. The original compatibility review used
[7e4be59](https://github.com/sai8951/sonivestigia/commit/7e4be59ece5ca952c7cfd0a99f3ab21c04251546).
The [authorized independent evaluation](omnia-independent-result.md)
passed on 2026-12-23 and its original artifacts are
[privately preserved](omnia-evidence.md). The [upgrade and clean-install
rehearsal](upgrade-0.2.0.md) passed on both native pairs, and installation
of the candidate wheel in Pyodide also passed.

The [pre-release validation summary](validation-0.2.0.md) records the
runtime and package verification before publication.

[Post-release verification](#post-release-verification) was completed
on 2026-12-25. Both published distribution files matched the approved
SHA-256 digests, and all 153 regression tests passed against the
installed PyPI wheel.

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

### P1 upgrade rehearsal

- [x] [Upgrade from published 0.1.0](upgrade-0.2.0.md#native-verification)
  in clean environments outside the checkout on Python 3.10.20 / NumPy
  1.23.0 and Python 3.13.18 / NumPy 2.5.5. Verified the PyPI wheel digest,
  imports, unchanged dependencies, installed candidate members, pip check,
  unchanged Mono example, and byte-identical compatibility fixture records
  across all 12 cases per environment. All 91 legacy tests passed on
  each 0.1.0 baseline and all 153 current tests passed after upgrade.
- [x] [Install 0.2.0 in separate clean environments](upgrade-0.2.0.md#omnia-after-upgrade-and-clean-installation)
  for both native pairs. Verify public imports, both examples, callbacks,
  wheel member identity, pip check and imports outside the source checkout.
  All 153 current tests passed in each fresh installation. Also install the
  [frozen wheel in Pyodide](upgrade-0.2.0.md#wheel-installation-in-pyodide)
  and verify metadata, imports, both examples and Omnia batch/stream
  callbacks using the installed package.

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
- [x] Freeze the source revision and defaults. Confirm the 22,050 Hz clock,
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
- [x] [Separate AAC decoding, left padding and initial score history](omnia-validation.md#first-attacks-in-21-exploratory-recordings)
  on 21 exploratory clips. Keep early detections in the scoring population.
- [x] [Walk through the README and rendered package description](#first-use-walkthrough)
  from a new user's perspective. Cover input preparation, module choice,
  [low frequencies](omnia-low-frequency.md), [beating](omnia-periodic.md)
  and the limits of attack counts and timestamps.
- [x] Maintainer waived the optional first-time reader feedback for 0.2.0
  on 2026-12-23. The walkthrough below verifies the instructions without
  a user study.
- [x] Complete the [technical review of 25 exploratory recordings](omnia-validation.md#exploratory-review-of-25-recordings).
  Water droplets and flowing water replace rain for this review. No
  generalization to natural rain or perceived events is claimed.
- [x] Record the maintainer-approved deferral allowed by the
  [P0 protocol](omnia-evaluation.md#p0--permission-to-start).
  The [two-listener study](omnia.md#listener-agreement-in-future-research)
  remains unperformed. Limit accuracy claims to evaluated synthetic
  conditions. Exclude all recordings and derivatives from tuning and
  independent evaluation. The [source audit](omnia-separation.md) and
  maintainer's prior-run confirmation are recorded. The [authorized independent
  run](omnia-independent-result.md) retained these exclusions and claim limits.

### First-use walkthrough

Reviewed the local 0.2.0 description and examples from the perspective
of a new user. No external reader participated. The frozen evaluation
wheel remains unchanged. A separate documentation preview was built
from source with the revised README and Omnia guide.

- Core, Mono and Omnia appear in the same order in the overview, examples
  and API links. The examples need no audio files. The input notes cover
  channel mixing, integer scaling and passing the original sample rate.
- A fresh virtual environment installed the preview wheel from a local
  package directory. Version lookup reported 0.2.0 and pip check passed.
  Also ran the examples against the frozen evaluation wheel. Core reported
  11.61 ms and Mono estimated 220.01 Hz. Omnia reported 0.244 s in both
  batch and streaming examples for a burst beginning at 0.250 s.
  The guide explains frame centers and distinguishes an empty list of
  detections from an unrequested output.
- The preview passed the source audit and strict Twine checks on the
  sdist and wheel. The wheel description matched the README and rendered
  locally with readme-renderer. Checked all 31 README links against
  repository paths and anchors in the referenced remote-tracking branches.
  All 23 documentation pages are indexed. Links to updated development
  guides avoid the former Texture name and obsolete package inventory.
- Before publishing, switch development links to stable URLs, rebuild
  from the final revision and repeat the rendered-description checks.
  Local installation does not verify availability on PyPI.

### Independent evaluation entry conditions

- [x] Implement the [development runner](../benchmarks/omnia_evaluate.py) and
  [reproduce the development results](omnia-rehearsal.md) on seeds 0–19.
- [x] [Review the development scorer and entry conditions](omnia-rehearsal.md#p0-runner-review-and-entry-decision).
  The reviewed procedure was subsequently authorized and executed once.
- [x] [Reject inconsistent manifests and predictions](omnia-rehearsal.md#integrity-retest),
  retain failure evidence and repeat the clean rehearsal, six malformed-record
  probes and isolated failures of each scoring criterion.
- [x] Freeze the [candidate wheel and native environment](#native-evaluation-candidate),
  generator and development scorer. Verify the installed package.
- [x] Fix the [independent configuration and blank report](omnia-report.md),
  manifest schema and exclusions. [Rehearse the report](omnia-rehearsal.md#independent-configuration-and-report-rehearsal)
  on all 780 development clips. Keep parameter search disabled.
- [x] Freeze the [final independent invocation and execution path](omnia-run.md).
  Rehearse it on all 780 development fixtures using the installed native
  candidate, with the dated run record, exclusion inventory and full
  verified report. Verify the development manifest and predictions match
  the retained records and authorization and overlap checks stop before
  analysis. All 153 tests passed.
- [x] Fix the [independent evaluation protocol](omnia-evaluation.md).
  Preserve the seed-dependent frequency and phase shift. Record the
  full population, rounding, edge policy, grouping, scoring and verdicts.
  The reviewed candidate and protocol were confirmed before execution.
- [x] Reserve seeds 100–119 per condition and [review known source/session
  lineage, prior logs and the development manifest](omnia-separation.md).
  Exclude seeds 0–19, stress probes, all earlier recordings and variants
  of development sources. The retained manifest has 780 distinct PCM
  hashes across 20 development groups. No reserved input was read or
  generated for this review.
- [x] Record [maintainer confirmation](omnia-separation.md#independent-reservation-and-remaining-checks)
  that there were no unrecorded external experiments. Attach the reviewed
  inventory and exclusion manifest to the dated [rehearsal run record](omnia-run.md#archived-rehearsal-evidence).
  The final invocation archives the same exclusion evidence before scoring.
- [x] Obtain explicit approval for the independent run. The maintainer
  approved on 2026-12-23; [run `independent-v1`](omnia-independent-result.md#run-record)
  generated and hashed the frozen inputs once after that approval.
  Source group, key and PCM hash intersections with the excluded development
  manifest were empty before scoring. The archived manifest and predictions
  are complete and verified. All results including four missed starts
  are retained, with no rerun or evaluation-driven change. The split is now
  opened and its evidence is preserved.
- [x] [Preserve the original independent evaluation evidence](omnia-evidence.md)
  in a private compressed archive. Full restoration, member checksums and
  all 780 original PCM slice digests verified. Keep this population and
  derivatives excluded from further development, tuning or regression tests.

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

### Independent attack and control verdict

**Pass** on 2026-12-23. The [full independent report](omnia-independent-result.md)
covers 780 clips in 20 seed groups, with pooled F1 0.999794, family recalls
1.000000 / 0.998765 / 1.000000 for impulse, burst and decay, pooled median
absolute error 3.628118 ms, and zero false positives over 40 minutes of
negative controls. All frozen inclusive gates passed. The result uses
the fixed native candidate and protocol; the physical preflight passed.
The [installed-wheel runtime and performance review](validation-0.2.0.md#installed-wheel-runtime-checks)
and upgrade and clean-install rehearsal passed subsequently. Publication was subsequently approved and completed on 2026-12-23.

### Candidate and artifact checklist

- [x] Prepare [0.2.0 release notes](../CHANGELOG.md), [compatibility notes](upgrade-0.2.0.md)
  and [validation report](validation-0.2.0.md). Recheck the 0.2.0 versions
  in pyproject.toml and CITATION.cff. README links target the intended
  release tag; verify the rendered description and target tree before merge.
- [x] Review [publishing.md](publishing.md), licensing, notices, included
  benchmarks and package contents. Build the pre-merge wheel from the
  sdist and audit both with strict Twine checks. Exclude private files,
  evaluation archives and local results. Record exact local artifact
  hashes with the private pre-release review.
- [x] Update the [Phase 2 roadmap](roadmap.md) for verified local 0.2.0
  deliverables and keep distribution unchecked until the approved files
  are published. Deferred Phase 2 research remains open.

Before merge approval, all six [CI jobs](../.github/workflows/ci.yml) must
pass on the exact dev/v020 SHA, including Python 3.10 / NumPy 1.23.0.
The CI workflow runs both examples, pytest and the Mono accuracy script
on the installed wheel. The installed-wheel Omnia validation and runtime
evidence is linked above. The authoritative outcome is the
[Actions run for the candidate revision](https://github.com/sai8951/sonivestigia/actions/workflows/ci.yml?query=branch%3Adev%2Fv020).

### After explicit main merge approval, before publication

- [x] Confirm all six CI jobs on the exact final main SHA.
- [x] Run manual prepare on main. Review the exact artifact, SHA, run ID,
  two file digests and approval checksum. Confirm the evaluated package
  code and configuration match the release candidate. Document any
  documentation-only differences. Revalidate changes affecting behavior.

## P2 · authorized publication and verification

- [x] Obtain explicit release approval and merge the reviewed revision.
- [x] Confirm the final main CI results.
- [x] Prepare and inspect the final distribution files.
- [x] Tag the approved revision as `v0.2.0`.
- [x] Publish the approved files using PyPI Trusted Publishing.
- [x] Verify both published distribution files against the approved
  SHA-256 digests.
- [x] Install the verified public wheel outside the source checkout
  and confirm package metadata, dependencies and import location.
- [x] Verify Core, Mono and Omnia behavior using the published package.
- [x] Run all 153 regression tests against the installed public wheel.
- [x] Record the publication and post-release verification results.

### Published release

- Version: `0.2.0`
- Publication date: 2026-12-23
- [PyPI release](https://pypi.org/project/sonivestigia/0.2.0/)
- [Source tag v0.2.0](https://github.com/sai8951/sonivestigia/tree/v0.2.0)
- [Approved prepare run 51319037396](https://github.com/sai8951/sonivestigia/actions/runs/51319037396)
- Publication method: PyPI Trusted Publishing

### Approved distribution artifacts

| File | SHA-256 |
| --- | --- |
| `sonivestigia-0.2.0-py3-none-any.whl` | `5aa6bfe30236931f77bc50ca450e2d143384367265e91ffd96d00f6e825c79c8` |
| `sonivestigia-0.2.0.tar.gz` | `51be839dc36fd29f18c911362d06ab2e985073fcafd6dc08b4f0054ca327de4b` |

Approval checksum of the two-file manifest:

`f23efc5a0d226156fd91287bade423945f3340fa1e8ee4b4033c9f84a4e0ff12`

These are the final approved publication artifacts, not the earlier
frozen independent evaluation candidate. All 11 Python package files
in the final wheel were confirmed to be byte-identical to those in
the independent evaluation wheel before publication.

### Post-release verification

**Result: PASS — 2026-12-25**

Both distribution files were downloaded directly from PyPI without
using the pip cache. Their SHA-256 digests matched the approved
publication artifacts.

The existing isolated Conda release-testing environment was reused.
The previously installed Sonivestigia package was uninstalled and
replaced with the verified public wheel using `--no-index --no-deps`.
This was a fresh package installation, not a reconstruction of the
entire Conda environment.

#### Verification environment

| Component | Version |
| --- | --- |
| Platform | macOS, Apple Silicon (arm64) |
| Python | 3.12.16 |
| NumPy | 2.5.5 |
| pytest | 9.2.0 |
| Sonivestigia | 0.2.0 |

#### Verification results

| Check | Observed result | Status |
| --- | --- | --- |
| Published wheel SHA-256 | Exact match | PASS |
| Published sdist SHA-256 | Exact match | PASS |
| Public wheel installation | Successful | PASS |
| Package metadata | Version 0.2.0 | PASS |
| Import location | Environment site-packages | PASS |
| Dependency consistency | No broken requirements found | PASS |
| Core hop duration | 11.609977 ms | PASS |
| Mono median F0 for a 220 Hz tone | 220.00945 Hz | PASS |
| Mono offline event | Frames 0–173 (exclusive stop) | PASS |
| Mono streaming event | Identical to offline event | PASS |
| Omnia spectral analysis | Peak centroid 4886 Hz | PASS |
| Omnia first attack | 0.255 s (reference: 0.250 s) | PASS |
| Omnia second attack | 0.755 s (reference: 0.750 s) | PASS |
| Full regression suite | 153/153 passed in 5.59 s | PASS |

The official examples and regression tests were taken from the
SHA-256-verified public sdist. Python isolated mode and an empty
pytest configuration were used to prevent the extracted source tree
from overriding the installed package.

#### Verification commands

After downloading both distributions from PyPI and recording the
approved digests in `SHA256SUMS`, the following commands were used:

~~~sh
shasum -a 256 -c SHA256SUMS

python -m pip uninstall -y sonivestigia
python -m pip install --no-index --no-deps \
  ./sonivestigia-0.2.0-py3-none-any.whl

python -m pip check
python -m pip show sonivestigia

tar -xzf sonivestigia-0.2.0.tar.gz
cd sonivestigia-0.2.0

python -I examples/mono.py
python -I examples/omnia.py

python -m pip install 'pytest>=7'
python -m pip check
python -I -m pytest -q -c /dev/null tests
~~~

The final regression test output was:

~~~text
153 passed in 5.59s
~~~

The independent evaluation dataset was not reused. This verification
establishes distribution integrity and functional behavior of the
published wheel, not a new independent accuracy evaluation.

The temporary release-testing Conda environment
(`sonivestigia-release-test`) was removed after successful verification.

## Separate research

[Periodicity, recurrence, prediction error, signed level changes and
offsets](omnia-descriptors.md) are future work. Their implementation,
comparative experiments and API choices have no place on the critical
path for 0.2.0. A reproducible defect in the current contract still needs
triage before release.

## Native evaluation candidate

The P0 snapshot is [43b20e115b41a9822d1c59888b3faff8241d284f](https://github.com/sai8951/sonivestigia/commit/43b20e115b41a9822d1c59888b3faff8241d284f).
Only pyproject.toml and CITATION.cff changed from 55a0d5a. Both identify
0.2.0. Use the exact wheel digest below for evaluation. A version number
alone cannot distinguish this local build from a future published build.

### Artifact record

Local files are under the ignored directory `dist/p0-020/`. Preserve the
original artifacts and logs. The [pip lock](p0-0.2.0-macos-arm64.lock) is
tracked alongside this record on GitHub, outside the candidate archives.

| File | SHA-256 |
| --- | --- |
| artifacts/sonivestigia-0.2.0-py3-none-any.whl | `ae31c59c7a652fff7acfc5429fac6897b5fc5a3001d3af627ee0295567ff8daf` |
| artifacts/sonivestigia-0.2.0.tar.gz | `28ac1e646944ccecf068128ef36da89df60231ffc805452f12d7d620758ab37e` |
| p0-0.2.0-macos-arm64.lock | `fafdc25b1baa303a1e004f1203c77d6217b33d3ce4a7e081bdfe9b6a75508576` |
| benchmarks/windows.py | `0c91423a7b654fd4ee6f333f0118d0754a93373dda101ec62343ddc46c57028b` |
| benchmarks/omnia_evaluate.py | `4b0f6ffce183380e9f80a4273fb57b0b7468b695266015602123fc04291e28dd` |
| docs/omnia-evaluation.md | `b3b4e43ca1cc953b4375d149aa6df79935e4e2cafa67ffcc8f8b9440ff7bf523` |
| development/report.json | `e5843cae087fd9808502748ce199cabf02644c8488f54e36c1d5f496d5d68912` |

Apple M4 Pro, macOS 27.2.1 arm64, conda-forge CPython 3.13.18
(`python-3.13.18-h7ab1b9b_101_cp313.conda`, archive SHA-256
`132c882d488b6db48d3e4221b82561c562e11be355bba4225000df6e2d0585ec`).
Interpreter executable SHA-256 on this host was
`a1252d269b1f3f2a60331194e5344ebb994a667afde0c29d3ad0da539717b9d4`.
The lock pins eight pip wheels including NumPy 2.5.5 (default_rng PCG64),
pytest 9.2.0, pip 26.3.1 and setuptools 84.2.1. It does not capture
the OS or base interpreter libraries. These pins apply to this native
evaluation only. The public runtime requirement remains NumPy ≥ 1.23.

### Reproduction and results

Built an sdist from a clean git archive of the pinned commit with
setuptools.build_meta.build_sdist. Used build_wheel on the extracted
sdist. A fresh extraction and second wheel build produced identical
wheel bytes. Archive timestamps may vary on fresh sdist creation.
The source audit passed against the pinned checkout. Compare digests
before installation and stop on any mismatch.

To repeat from the repository root with the archived files, use the
specified Python as python3.13 and a new temporary environment.
The deps directory contains the eight wheels downloaded with pip download
using binary distributions only. It can be repopulated from the lock with
`pip download --only-binary=:all: --require-hashes -r docs/p0-0.2.0-macos-arm64.lock -d dist/p0-020/deps`.

```sh
set -eu
unset PYTHONPATH
export PYTHONNOUSERSITE=1 PYTHONHASHSEED=0 SOURCE_DATE_EPOCH=1798005725
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1
D="$PWD/dist/p0-020"
T=$(mktemp -d)
P="$T/env/bin/python"
shasum -a 256 "$D"/artifacts/* docs/p0-0.2.0-macos-arm64.lock
python3.13 -m venv "$T/env"
"$P" -m pip install --no-index --find-links "$D/deps" --require-hashes -r docs/p0-0.2.0-macos-arm64.lock
"$P" -m pip install --no-index --no-deps "$D/artifacts/sonivestigia-0.2.0-py3-none-any.whl"
"$P" -m pip check
tar -xf "$D/artifacts/sonivestigia-0.2.0.tar.gz" -C "$T"
cd "$T/sonivestigia-0.2.0"
"$P" -c 'import sonivestigia, sys; assert sonivestigia.__file__.startswith(sys.prefix)'
"$P" -I -m pytest -q -c /dev/null tests
"$P" -I examples/mono.py
"$P" -I examples/omnia.py
"$P" -m benchmarks.omnia_evaluate "$T/development"
```

- Core and Mono remained unchanged. The installed wheel passed pip check,
  both examples, all three README snippets and 147 tests. All tests also
  passed from an external temporary directory without the src tree.
- Omnia reproduced the [development rehearsal](omnia-rehearsal.md#integrity-retest)
  on 780 clips. The input manifest and predictions matched both previous
  digests. F1 was 0.999589, median absolute error 3.76 ms and the control
  rate 0.05/min. This command only accepts development seeds 0–19.
- The candidate reproduction used development inputs. The separate
  [independent run](omnia-independent-result.md) later recorded the approved
  configuration digest and evaluated the frozen candidate once. Compare
  final release files against this snapshot and account for documentation
  and metadata differences. The [Pyodide wheel and native upgrade
  rehearsals](upgrade-0.2.0.md) subsequently passed. The full final
  supported-version matrix and publication checks remain separate.
