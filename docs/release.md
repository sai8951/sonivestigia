# Phase 1 release review

The first ten README items describe implemented capabilities. The last
two remain open until validation and distribution checks are complete.

| Scope | Evidence | Remaining work |
| --- | --- | --- |
| PCM, resampler, YIN, periodicity and spectra | [Streaming tests](../tests/test_stream.py), [tone tests](../tests/test_browser_features.py), [accuracy profile](../benchmarks/accuracy.py) | Confirm the hosted CI matrix passes on the release commit. |
| Harmonics, resonances and breathy voice | [Whisper tests](../tests/test_whisper.py) | Check that examples and API docs describe the estimates and their limits. |
| Segmentation, contour and vibrato | [Events](../tests/test_events.py), [online tests](../tests/test_event_stream.py), [callbacks](../tests/test_callbacks.py) | Verify the callback contract against the packaged example and tests. |
| Validation and documentation | [API](api.md), [example](../examples/mono.py), [profiles](phase1.md) | Validate the release candidate across supported runtimes. Local recording profiles require private inputs and FFmpeg. |
| Distribution | One pure Python wheel with core and mono, NumPy as the only runtime dependency | Choose a release version, synchronize CITATION.cff, verify package metadata and publish only after approval. |

## Compatibility checks

- [x] Test the installed wheel from the source archive on Python 3.10.20
  with NumPy 1.23.0 in an isolated environment. Dependency checks, the
  example, the test suite and the synthetic accuracy profile passed locally.
- [x] Configure [GitHub Actions](https://github.com/sai8951/sonivestigia/blob/main/.github/workflows/ci.yml)
  for Python 3.10 through 3.14 with compatible NumPy, plus a separate
  Python 3.10 job pinned to NumPy 1.23.0.
- [x] All six jobs passed on [the initial implementation at 9521847](https://github.com/sai8951/sonivestigia/actions/runs/50739674251).
- [ ] Confirm all six jobs on the release commit. The jobs install the
  wheel in a fresh environment and ignore the development pytest source path.

## License and third-party notices

- [x] Check the MIT license and project copyright in [LICENSE](../LICENSE).
- [x] Review the library code, tests and external dependencies at `9521847`.
  See [third-party notices and references](provenance.md) for findings and scope.
- [ ] Recheck changes since that review and resolve any undocumented external
  sources before tagging a release.
- [ ] Inspect each release archive for the MIT license and exclude recordings,
  artwork and local experiment outputs. Use synthetic PCM in public CI.

## Application documentation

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


## Future research

[Comparative evaluation](research.md#evidence-and-open-comparisons) can follow
the OSS release. Candidate studies include annotated vocal events and
unpitched passages, comparisons across pitch estimators, and repeated
performance measurements across devices. Keep claims in release materials
limited to demonstrated behavior and measured conditions.
