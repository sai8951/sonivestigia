# Development roadmap

[← Back to README · Documentation](https://github.com/sai8951/sonivestigia/blob/main/README.md#documentation)

[Core and Mono 0.1.0](https://github.com/sai8951/sonivestigia/blob/main/docs/0.1.0.md) covers Phase 1.
Omnia is in development. Poly is planned.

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

## Phase 2 — Non-F0-Based Feature Tracking

**Sonivestigia Omnia**

[0.2.0 release checklist and upgrade review](release-0.2.0.md)

[Proposed 0.2.0 functional scope](omnia-scope.md) · [Future descriptor research](omnia-descriptors.md)

[Public API and examples](omnia-api.md) · [Implementation checks](omnia-validation.md)

Omnia tracks the combined acoustic structure of any number of sources.
It shares Core with Mono and defines its own measurements and attacks.

The [0.2.0 research plan](omnia.md) defines the first milestone for
band energy, spectral change and attack detection. Event segmentation
and environmental sound analysis remain later Phase 2 work.

Extending acoustic analysis beyond fundamental frequency to characterize sounds with or without a stable pitch.

- [ ] Frequency-band energy tracking
- [ ] Spectral structure and temporal evolution
- [ ] Transient detection
- [ ] Aperiodic and noise-like sound analysis
- [ ] Acoustic event segmentation
- [ ] Environmental sound analysis
- [ ] Validation and benchmarking
- [ ] [Python package distribution](https://pypi.org/project/sonivestigia/)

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

For development, install locally with `python -m pip install -e ".[test]"` and run `python -m pytest`.

- [Validation plan](https://github.com/sai8951/sonivestigia/blob/main/docs/phase1.md) and [0.1.0 results](https://github.com/sai8951/sonivestigia/blob/main/docs/validation-0.1.0.md)
- [Release checklist](https://github.com/sai8951/sonivestigia/blob/main/docs/release.md) and [publishing instructions](https://github.com/sai8951/sonivestigia/blob/main/docs/publishing.md)
