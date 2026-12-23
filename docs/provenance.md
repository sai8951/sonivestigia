# Third-party notices and foundational references

[← Back to README · Documentation](https://github.com/sai8951/sonivestigia/blob/main/README.md#documentation)

## Review scope

The review of Sonivestigia 0.1.0.dev0 at `12434ab` covered source files,
tests, historical diffs, imports, build scripts and the contents of the
source distribution and wheel. No additional third-party code notice was
identified. History cannot establish the origin of unmarked snippets.
Check any newly identified sources and their terms before release.

## Distribution decisions

1. Keep **Copyright (c) 2026 sai8951** and the complete [MIT text](../LICENSE)
   in the repository, source distribution and wheel. Retain the copyright
   and permission notice when redistributing copies or substantial portions.
   See the [OSI license text](https://opensource.org/license/mit). The package
   metadata uses the SPDX identifier `MIT`. The root license covers the
   project's files. Repeating the text in every Python module is unnecessary.
2. NumPy is installed separately. Neither artifact contains NumPy code or
   binaries. The current distribution does not require a second license
   file for that dependency. If distributing NumPy itself, retain its
   [BSD notices and conditions](https://github.com/numpy/numpy/blob/main/LICENSE.txt)
   and review the bundled-library notices in the exact build, including
   binary distribution requirements. Do not relabel dependencies as MIT.
3. Setuptools, build, pytest and GitHub Actions are external tooling.
   The recording benchmark invokes separately installed FFmpeg and ffprobe.
   The WebAssembly benchmark imports a local Pyodide runtime from a
   separate local build. Source archives contain the benchmark scripts only.
   No third-party runtime, executable, model, example recording or experiment
   output belongs in either distribution.
4. Review source and wheel contents again for each release, especially when
   adding vendored code, datasets, binary wheels or browser bundles. Preserve
   incoming notices and check compatibility before including such material.

## Foundational references

These references explain the methods and numerical tools. They are distinct
from code provenance and license obligations. Use [CITATION.cff](../CITATION.cff)
to cite the software. Record the exact version, commit and analysis settings.

- **Pitch estimation.** A. de Cheveigné and H. Kawahara (2002).
  [YIN, a fundamental frequency estimator for speech and music](https://doi.org/10.1121/1.1458024).
  JASA 111(4), 1917–1930. Mono uses FFT autocorrelation to evaluate a
  difference function, cumulative normalization and parabolic refinement.
  Local candidate gates and breathy-voice recovery are implementation choices.
- **Resampling background.** J. O. Smith III and P. Gossett (1984).
  [A flexible sampling-rate conversion method](https://doi.org/10.1109/ICASSP.1984.1172555).
  ICASSP. Core uses an integer clock and a 32-tap sinc-windowed sinc kernel.
- **Spectral descriptors.** G. Tzanetakis and P. Cook (2002).
  [Musical Genre Classification of Audio Signals](https://www.ee.columbia.edu/~dpwe/papers/Tzan02-musgenre.pdf),
  IEEE Transactions on Speech and Audio Processing 10(5), 293–302.
  See the discussion of centroid and flux. Mono sums positive magnitude
  changes after normalization, whereas the paper describes squared differences.
- **Numerical computing.** C. R. Harris et al. (2020).
  [Array programming with NumPy](https://doi.org/10.1038/s41586-020-2649-2).
  Nature 585, 357–362. See the [NumPy citation guide](https://numpy.org/citing-numpy/).

The envelope-peak ranges, harmonic tolerances, event rules, whisper masks,
motion weighting and online window lengths are documented as project
heuristics. No specific publication was identified as their source.
See [API definitions and limitations](api.md) for the measured quantities.

See [related research](research.md) for comparisons with browser systems.

## 0.1.0 candidate review

The subsequent runtime changes through `7a21f8a` expose clock and stream
status, split periodic evidence from onset detection and carry a bounded
unpitched interval. The import changes reference only existing package
modules. Review of the delta, tests and benchmark changes identified no
additional external implementation or notice requirement. The release
preparation changes metadata, documentation and verification tooling only.
The earlier limitation concerning unmarked sources still applies.

## 0.2.0 candidate review

Compared the Core and Mono sources with the published 0.1.0 wheel.
The two added Omnia Python files implement the documented Hann-windowed
power descriptors and relative-rise detector using NumPy and the existing
Core resampler. The source review identified no newly bundled third-party
implementation or binary. NumPy remains the only runtime requirement.
The final distribution audit checks the MIT license and permits the
reviewed Python package, documentation, examples, tests and benchmark
scripts, with private recordings, experiment outputs, dependency wheels
and independent evaluation inputs outside both distributions.
