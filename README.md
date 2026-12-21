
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

One Python distribution, `sonivestigia`, contains two importable subpackages.
`sonivestigia.core` provides the shared frame clock and resampler.
`sonivestigia.mono` provides feature extraction and vocal event tracking.
Texture and Poly are planned for later phases.

### Three levels on one timeline

Mono tracks a voice at three levels using the same absolute frame indices.

| Level | What you receive | Callback |
| --- | --- | --- |
| Frame | Pitch, energy and spectral measurements, including during rests | `on_features` |
| Contour | Pitch movement, trend and vibrato across successive frames | `on_contour` |
| Event | Start, exclusive stop and connection to the preceding vocal event | `on_event` |

For example, a sustained note can yield many feature batches and several
contour segments while remaining a single event. Subscribe to any combination.
The stream keeps bounded analysis history even during long notes. Memory
used by outputs you choose to save grows with the amount retained.

## Development Roadmap

### Phase 1 — Single-F0 Tracking

**Sonivestigia Mono**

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

Sonivestigia grew out of the acoustic analysis engine developed for Vox Picta.
The engine was extracted into a general-purpose library so other projects can
use its measurements independently of the painting process.

Mono combines single-pitch estimation, spectral measurements and vocal
event tracking in a single NumPy pipeline. Applications can subscribe to
frame measurements, pitch contours and completed events independently.
The same Python code runs natively and under Pyodide.

**Integration status.** The [Vox Picta development build](https://github.com/sai8951/vox-picta/commit/222f02a6d80ffc540f7dad8295a9b2823e312c82)
uses Mono's public streaming API in all four voice modes. A manual trial
confirmed operation in Chrome on an iPhone over local HTTPS. The public
site still uses the original engine. Vox Picta is planned as a
**Reference Application** for Mono once the integration ships.

**Privacy and artwork.** Vox Picta processes your voice and creates your
painting in your browser. It never sends your recording or generated artwork
to a server, so the creator cannot collect them through the app. The only
paintings hosted on the server are the creator’s own sample images.

The creator claims no rights in the paintings you generate with Vox Picta.
Experiment, make as many paintings as you like, and share them freely.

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

Phase 1 features are frozen for the 0.1.0 release. See the [API reference](https://github.com/sai8951/sonivestigia/blob/main/docs/api.md),
[release checklist](https://github.com/sai8951/sonivestigia/blob/main/docs/release.md) and [validation plan](https://github.com/sai8951/sonivestigia/blob/main/docs/phase1.md).
Requires Python 3.10+ and NumPy 1.23+. NumPy is the only runtime dependency.

For the first release, install the verified local wheel with
`python -m pip install ./sonivestigia-0.1.0-py3-none-any.whl` from its directory.
Once published, install from PyPI with `python -m pip install sonivestigia==0.1.0`.
See the [release notes](https://github.com/sai8951/sonivestigia/blob/main/docs/0.1.0.md)
for supported use cases and limitations.

For development, install locally with `python -m pip install -e ".[test]"` and run `python -m pytest`.

```python
import numpy as np
from sonivestigia.mono import analyze

t = np.arange(48000) / 48000
f = analyze(0.2 * np.sin(2 * np.pi * 220 * t), sample_rate=48000)
print(np.nanmedian(f.f0_hz))  # approximately 220 Hz
```

Run `python examples/mono.py` for a [complete streaming example](https://github.com/sai8951/sonivestigia/blob/main/examples/mono.py).

```python
from sonivestigia.mono import Analyzer, detect_events

def analyze_stream(pcm_blocks, rate):
    analyzer = Analyzer(rate=rate)
    for block in pcm_blocks:
        analyzer.push(block)  # finite, mono PCM at a fixed sample rate
    features = analyzer.finish()
    return features, detect_events(features)
```

For bounded-memory capture use `Analyzer(rate, on_frames=consume, retain_features=False)`.
Process each block during capture and call `finish()` once to deliver remaining
frames. It returns `None` in this mode. Treat callback arrays as read-only.
Each column is one frame. Rows are F0 (Hz), RMS, centroid (Hz), confidence, flux,
harmonic fraction, voice-band fraction, flatness and voiced flag (0 or 1).
Whisper adds F1 and F2 estimates, then debug adds minimum and maximum amplitude.
The frame clock advances by 256 samples at 22,050 Hz. Missing F0 is NaN.

## Streaming vocal events

```python
from sonivestigia.mono import EventStream

def record_events(pcm_blocks, rate, on_features=None, on_contour=None, on_event=None):
    stream = EventStream(rate=rate, whisper=True, on_features=on_features,
                         on_contour=on_contour, on_event=on_event)
    for block in pcm_blocks:
        stream.push(block)
    stream.finish()
```

Provide any one or more callbacks. All use zero-based absolute frame indices.
For the same frames, raw measurements arrive before contour parts, followed by
the final event. Callbacks execute synchronously during `push()` or `finish()`.

| Callback | Coverage |
| --- | --- |
| `on_features(first, features)` | Every frame, including silence. Local index `i` is frame `first + i`. |
| `on_contour(part)` | One portion of an event, starting at `part.first`. |
| `on_event(event)` | One finalized event covering `[event.first, event.stop)`. |

**Array lifetime.** Callback arrays are read-only and safe to retain after the
callback returns, including after `finish()`. No copy is needed for reading.
Use `.copy()` to modify an array. Data retained by the caller is outside the
library's bounded-memory guarantee. See the [callback contract](https://github.com/sai8951/sonivestigia/blob/main/docs/phase1.md#callback-contract).

## About the Creator

Sonivestigia is an independent project by
**Sayaka Iwano** — [@sai8951](https://github.com/sai8951).

- PhD in Life Sciences — Kyoto University
- Former cell biologist
- AI engineer specializing in medical imaging
- Illustrator and Nihonga painter

Sonivestigia emerged from the intersection of
signal processing, computational art, and music.

## Citation

For research use, cite Sayaka Iwano, *Sonivestigia* (software), the version
used and the [source repository](https://github.com/sai8951/sonivestigia).
For development builds include the exact commit. See [CITATION.cff](https://github.com/sai8951/sonivestigia/blob/main/CITATION.cff).

See [foundational references and dependency notices](https://github.com/sai8951/sonivestigia/blob/main/docs/provenance.md)
and [related research on real-time voice analysis in browsers](https://github.com/sai8951/sonivestigia/blob/main/docs/research.md).

## License

Released under the [MIT License](https://github.com/sai8951/sonivestigia/blob/main/LICENSE).

---

*Sonivestigia — Tracing the footprints of sound.*
