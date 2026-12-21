# Phase 1 release review

The first ten README items describe implemented capabilities. The last
two remain open until validation and distribution checks are complete.

| Scope | Evidence | Remaining work |
| --- | --- | --- |
| PCM, resampler, YIN, periodicity and spectra | [Streaming tests](../tests/test_stream.py), [tone tests](../tests/test_browser_features.py), [accuracy profile](../benchmarks/accuracy.py) | Confirm the hosted CI matrix passes on the release commit. |
| Harmonics, resonances and breathy voice | [Whisper tests](../tests/test_whisper.py) | Expand independent reference cases for harmonic content and unpitched voice. Recording agreement alone cannot establish accuracy. |
| Segmentation, contour and vibrato | [Events](../tests/test_events.py), [online tests](../tests/test_event_stream.py), [callbacks](../tests/test_callbacks.py) | Recheck on target devices during application integration. |
| Validation and documentation | [API](api.md), [example](../examples/mono.py), [profiles](phase1.md) | Validate the release candidate across supported runtimes. Local recording profiles require private inputs and FFmpeg. |
| Distribution | One pure Python wheel with core and mono, NumPy as the only runtime dependency | Choose a release version, synchronize CITATION.cff, verify package metadata and publish only after approval. |

## Compatibility checks

- [x] Test the installed wheel from the source archive on Python 3.10.20
  with NumPy 1.23.0 in an isolated environment. Dependency checks, the
  example, the test suite and the synthetic accuracy profile passed locally.
- [x] Configure [GitHub Actions](https://github.com/sai8951/sonivestigia/blob/main/.github/workflows/ci.yml)
  for Python 3.10 through 3.14 with compatible NumPy, plus a separate
  Python 3.10 job pinned to NumPy 1.23.0.
- [ ] Confirm all six jobs on GitHub before release. The jobs install the
  wheel in a fresh environment and ignore the development pytest source path.

## Provenance and application scope

- [x] Identify the origin of the code. Sayaka Iwano extracted Sonivestigia
  from her own Vox Picta analysis engine. The MIT license covers Sonivestigia
  software. See the [extraction record](phase1.md).
- [ ] Review any third-party code, tests and required attribution notices.
- [ ] Inspect each release archive for the MIT license and exclude recordings,
  artwork and local experiment outputs. Use synthetic PCM in public CI.
- [x] Describe Vox Picta as a planned **Reference Application** for Mono.
  Integration is pending. The current app still runs its original engine.
- [x] Document the app’s client-side processing and the creator’s policy.
  Recordings and generated paintings stay in the browser. Only the creator’s
  sample paintings are hosted. The creator claims no rights in user-generated
  paintings and encourages sharing.

## Future Vox Picta integration

These checks belong to the application integration milestone. They do not
block releasing the standalone library.

- [ ] Pin the Mono version and test repeatability and mobile performance.
- [ ] Verify that browser processing still sends no recordings or generated
  artwork to a server. Retain the sample-only hosting policy.
- [ ] Update the Reference Application status after the integration ships.
