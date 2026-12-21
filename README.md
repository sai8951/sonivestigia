
# Sonivestigia

**Tracing the footprints of sound.**

A NumPy-based acoustic feature tracking toolkit for streaming audio analysis and creative applications.

*Project initiated: December 21, 2026*

## Overview

Sonivestigia is an open-source project for extracting and tracking the acoustic characteristics of sound over time.

Its name combines the Latin *soni* (of sound) and *vestigia* (traces or footprints).

Rather than treating sound as a static collection of features, Sonivestigia aims to capture how acoustic characteristics evolve, interact, and form distinct temporal patterns.

## Design Principles

- NumPy-based digital signal processing
- Streaming analysis with bounded audio buffering
- Deterministic and reproducible computations
- Minimal external dependencies
- Compatibility with native Python and WebAssembly through Pyodide
- Separation of acoustic analysis from application-specific interpretation
- No machine learning models required for core feature extraction

## Architecture

Sonivestigia is planned as a modular toolkit maintained in a single repository.

| Package | Purpose |
| --- | --- |
| `sonivestigia-core` | Shared signal processing and acoustic measurements |
| `sonivestigia-mono` | Single-F0 estimation and tracking |
| `sonivestigia-texture` | Non-F0-based acoustic feature tracking |
| `sonivestigia-poly` | Multi-F0 estimation and tracking |

Each module addresses a different aspect of acoustic analysis while sharing common signal processing components.

## Development Roadmap

### Phase 1 — Single-F0 Tracking

**Sonivestigia Mono**

Extraction and refinement of the existing acoustic analysis engine developed for Vox Picta.

- [ ] Streaming PCM analysis
- [ ] Windowed-sinc resampling
- [ ] FFT-based YIN pitch estimation
- [ ] Pitch confidence and periodicity
- [ ] RMS and spectral feature extraction
- [ ] Harmonic content analysis
- [ ] Formant estimation
- [ ] Breathy and unpitched vocal analysis
- [ ] Vocal event segmentation
- [ ] Pitch contour and vibrato analysis
- [ ] Validation, benchmarking, and API documentation
- [ ] Python package distribution

### Phase 2 — Non-F0-Based Feature Tracking

**Sonivestigia Texture**

Extending acoustic analysis beyond fundamental frequency to characterize sounds with or without a stable pitch.

- [ ] Frequency-band energy tracking
- [ ] Spectral structure and temporal evolution
- [ ] Transient detection
- [ ] Aperiodic and noise-like sound analysis
- [ ] Acoustic event segmentation
- [ ] Environmental sound analysis
- [ ] Validation and benchmarking
- [ ] Python package distribution

### Phase 3 — Multi-F0 Tracking

**Sonivestigia Poly**

Tracking multiple simultaneous fundamental frequencies within a mixed acoustic signal.

- [ ] Multi-F0 estimation
- [ ] Harmonic attribution
- [ ] Independent pitch contour tracking
- [ ] Overlapping pitched event analysis
- [ ] Polyphonic vocal and musical analysis
- [ ] Validation and benchmarking
- [ ] Python package distribution

## Applications

### Vox Picta

**Turn your voice into art.**

[Vox Picta](https://github.com/sai8951/vox-picta) is an experimental art and research project that translates vocal performance into Japanese-style paintings.

Sonivestigia originates from the acoustic analysis engine developed for Vox Picta.

The initial implementation focuses on monophonic vocal analysis, including pitch, dynamics, timbre, vibrato, and breathiness.

Vox Picta serves as an existing application and a practical starting point for the development of Sonivestigia.

**[Try Vox Picta](https://sai8951.github.io/vox-picta/)**

### Sonus Pictus

*Planned project.*

An experimental art project exploring the transformation of general acoustic phenomena into paintings, including musical instruments, environmental sounds, and non-pitched acoustic events.

Sonus Pictus is intended to serve as an application of Sonivestigia Texture and potentially Sonivestigia Poly.

### Other Potential Applications

- Acoustic signal analysis
- Music information retrieval
- Vocal performance analysis
- Audio visualization
- Interactive art installations
- Browser-based audio processing
- Scientific research and education

## Project Status

Sonivestigia is currently in the planning and extraction stage.

The initial single-F0 analysis engine has been implemented within Vox Picta but has not yet been released as an independent package.

The roadmap describes planned capabilities, not currently available features.

## About the Creator

Sonivestigia is an independent project by
**Sayaka Iwano** — [@sai8951](https://github.com/sai8951).

- PhD in Life Sciences — Kyoto University
- Former cell biologist
- AI engineer specializing in medical imaging
- Illustrator and Nihonga painter

Sonivestigia emerged from the intersection of
signal processing, computational art, and music.

## License

Released under the [MIT License](LICENSE).

---

*Sonivestigia — Tracing the footprints of sound.*
