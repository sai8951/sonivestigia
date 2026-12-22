# Phase 1 release review

[← Back to README · Documentation](https://github.com/sai8951/sonivestigia/blob/main/README.md#documentation)

Core and Mono features are frozen at the API of `7a21f8a`. The local
candidate uses the final `0.1.0` version string. Distribution remains
open until the approved artifacts have been published and tested.

- [Release notes and limitations](0.1.0.md)
- [Benchmark methods](phase1.md) and [candidate summary](validation-0.1.0.md)
- [Build, review and publication procedure](publishing.md)
- [Vox Picta migration plan](vox-picta-migration.md)

## Development checkpoint at 7a21f8a

- [x] All six CI jobs passed on the source tree now identified by `7a21f8a`,
  including Python 3.10 with NumPy 1.23.0.
- [x] Rebuilt the 0.1.0.dev0 source distribution from the commit and built
  the wheel from that archive. Both contain LICENSE. No private recordings,
  paintings or local results were included. The installed wheel passed 91
  tests, the streaming example and the native synthetic accuracy profile.
- [x] Checked the API changes against the streaming example and the application.
  See the [integration notes](phase1.md#application-trial).
- [x] Repeat native and Pyodide validation on the selected release candidate.
  Record runtime versions, settings, accuracy, memory and latency in a brief
  summary. Keep private inputs and raw experiment outputs out of Git.

## Compatibility checks

- [x] Test the installed wheel from the source archive on Python 3.10.20
  with NumPy 1.23.0 in an isolated environment. Dependency checks, the
  example, the test suite and the synthetic accuracy profile passed locally.
- [x] Configure [GitHub Actions](https://github.com/sai8951/sonivestigia/blob/main/.github/workflows/ci.yml)
  for Python 3.10 through 3.14 with compatible NumPy, plus a separate
  Python 3.10 job pinned to NumPy 1.23.0.
- [x] All six jobs passed on the initial implementation tree at `12434ab`.
- [ ] Confirm all six jobs on the release commit. The jobs install the
  wheel in a fresh environment and ignore the development pytest source path.

## License and third-party notices

- [x] Check the MIT license and project copyright in [LICENSE](../LICENSE).
- [x] Review the library code, tests and external dependencies at `12434ab`.
  See [third-party notices and references](provenance.md) for findings and scope.
- [x] Recheck changes since that review and resolve any undocumented external
  sources before tagging a release.
- [x] Inspect both local candidate archives for the MIT license and exclude recordings,
  artwork and local experiment outputs. Use synthetic PCM in public CI.

## Application documentation

- [x] Describe Vox Picta as a planned **Reference Application** for Mono.
  The development branch uses Mono. Production still runs the original engine.
- [x] Document the app’s client-side processing and the creator’s policy.
  Recordings and generated paintings stay in the browser. Only the creator’s
  sample paintings are hosted. The creator claims no rights in user-generated
  paintings and encourages sharing.

## PyPI release sequence

- [ ] Confirm account access and two-factor authentication. Register the GitHub
  pending publisher for `sai8951/sonivestigia`, `publish.yml`, environment
  `pypi`. Configure the GitHub environment and allowed release tags.
- [x] Select the first release version, update pyproject.toml and CITATION.cff,
  prepare release notes and review README installation instructions.
- [ ] Confirm all six CI jobs on the final main commit. Manually run
  `prepare` on main. Record the commit SHA, run ID, both file hashes and
  approval checksum after checking the downloaded files.
- [ ] After approval, tag that exact commit and manually dispatch `publish`
  on the tag with the approved run ID and checksum. Follow the
  [Trusted Publishing procedure](publishing.md).
- [ ] Compare both published hashes and verify a fresh PyPI installation.

## Vox Picta integration

These checks belong to the application integration milestone. They do not
block releasing the standalone library.

- [x] Verify the development integration, desktop repeatability and basic
  operation on an iPhone. See the [trial scope](phase1.md#application-trial).
- [ ] Pin the shipped version and measure end-to-end latency and memory on
  target devices. Repeat the same-input painting check on the release build.
- [ ] Verify that browser processing still sends no recordings or generated
  artwork to a server. Retain the sample-only hosting policy.
- [ ] Update the Reference Application status after the integration ships.


## Future research

[Comparative evaluation](research.md#evidence-and-open-comparisons) can follow
the OSS release. Candidate studies include annotated vocal events and
unpitched passages, comparisons across pitch estimators, and repeated
performance measurements across devices. Keep claims in release materials
limited to demonstrated behavior and measured conditions.
