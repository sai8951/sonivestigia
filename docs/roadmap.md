# Development roadmap

[← Back to README · Documentation](https://github.com/sai8951/sonivestigia/blob/main/README.md#documentation)

[Core and Mono 0.1.0](https://github.com/sai8951/sonivestigia/blob/main/docs/0.1.0.md) covers Phase 1.

[Sonivestigia 0.2.0](https://pypi.org/project/sonivestigia/0.2.0/),
introducing Omnia, was published on 2026-12-23 following independent
validation and release approval. Post-release verification was
completed on 2026-12-25.

Phase 1 and the defined Phase 2 release scope are complete.
Further Mono and Omnia research remains open. Poly is planned.

## Phase 1 — Single-F0 Tracking

**Sonivestigia Core and Mono**

Extraction and refinement of the existing acoustic analysis engine developed for Vox Picta.

- [x] Streaming PCM analysis
- [x] Windowed-sinc resampling
- [x] FFT-based YIN pitch estimation
- [x] Pitch confidence from periodicity (YIN and optional breathy-voice support)
- [x] RMS and spectral feature extraction
- [x] Harmonic content analysis
- [x] Formant estimation (F1/F2 envelope peaks in whisper mode)
- [x] Breathy and unpitched vocal analysis
- [x] Vocal event segmentation
- [x] Pitch contour and vibrato analysis
- [x] Validation, benchmarking, and API documentation
- [x] [Python package distribution](https://pypi.org/project/sonivestigia/)

### Future Mono research — higher formants (F3–F5)

Investigate whether Mono can reliably estimate the third through fifth
vocal tract resonances in voiced and whispered speech. The current
whisper-mode F1/F2 outputs are spectral envelope peak estimates. Simply
numbering the next three peaks could mislabel harmonics or noise.

- Compare envelope peak tracking and linear prediction on synthetic
  vowels with known resonances. Vary F0, resonance spacing, bandwidth,
  input sample rate and background noise. Include missing and merged peaks.
- Check generalization on separately annotated recordings from unseen
  speakers. Report absolute error in Hz, coverage, missed and spurious
  estimates, and track swaps separately for each formant and voice mode.
- Define when to withhold an estimate, measure streaming delay and cost
  in native Python and Pyodide, and verify unchanged F0 and F1/F2 outputs.

Decide which formants, if any, merit public outputs after validation.
This research is outside the 0.2.0 release criteria.

## Phase 2 — Non-F0-Based Feature Tracking

**Sonivestigia Omnia**

[0.2.0 release checklist and upgrade review](release-0.2.0.md)

[0.2.0 functional scope](omnia-scope.md) · [Future descriptor research](omnia-descriptors.md)

[Public API and examples](omnia-api.md) · [Implementation checks](omnia-validation.md)

Omnia tracks the combined acoustic structure of any number of sources.
It shares Core with Mono and defines its own measurements and attacks.

### 0.2.0 scope

The [research plan](omnia.md) covers acoustic measurements on mixtures,
including environmental recordings. Applications decide which sounds matter.

- [x] Frequency-band energy tracking (eight bands)
- [x] Spectral structure and temporal evolution (centroid, flatness and spectral change)
- [x] Transient detection (relative level rises reported as attacks)
- [x] Batch and streaming analysis with selectable outputs
- [x] [Development validation and benchmarking](omnia-validation.md) and [evaluation rehearsal](omnia-rehearsal.md)
- [x] [Exploratory technical review of 25 recordings](omnia-validation.md#exploratory-review-of-25-recordings)
- [x] [Independent synthetic evaluation](omnia-independent-result.md) and [evidence preservation](omnia-evidence.md)
- [x] [Upgrade, clean-install and Pyodide wheel verification](upgrade-0.2.0.md)
- [x] [Pre-merge release validation and local distribution verification](validation-0.2.0.md)
- [x] [Python package distribution](https://pypi.org/project/sonivestigia/0.2.0/)
- [x] [Post-release artifact integrity and functional verification](release-0.2.0.md#post-release-verification)

### Later Phase 2 research

- [ ] [Two-listener study of perceived onsets](omnia.md#listener-agreement-in-future-research)
- [ ] Aperiodic and noise-like sound analysis beyond spectral flatness
- [ ] Acoustic event segmentation with onset and offset boundaries
- [ ] Environmental sound analysis across varied real-world recordings and listening conditions

## Phase 3 — Multi-F0 Tracking

**Sonivestigia Poly**

Tracking multiple simultaneous fundamental frequencies within a mixed acoustic signal.

- [ ] Multi-F0 estimation
- [ ] Harmonic attribution
- [ ] Independent pitch contour tracking
- [ ] Overlapping pitched event analysis
- [ ] Polyphonic vocal and musical analysis
- [ ] Validation and benchmarking
- [ ] Python package distribution

## Development and releases

For local development, follow the
[development environment setup](../README.md#development-environment)
to create or update the dedicated Conda environment and run the
regression tests.

- [Validation plan](phase1.md) and [0.1.0 results](validation-0.1.0.md)
- [0.1.0 release checklist](release.md)
- [0.2.0 release checklist and verification results](release-0.2.0.md)
- [Publishing instructions](publishing.md)
