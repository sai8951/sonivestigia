# Project background

[← Back to README · Documentation](https://github.com/sai8951/sonivestigia/blob/main/README.md#documentation)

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

## About the Creator

Sonivestigia is an independent project by
**Sayaka Iwano** — [@sai8951](https://github.com/sai8951).

- PhD in Life Sciences — Kyoto University
- Former cell biologist
- AI engineer specializing in medical imaging
- Illustrator and Nihonga painter

Sonivestigia emerged from the intersection of
signal processing, computational art, and music.

See [foundational references and dependency notices](https://github.com/sai8951/sonivestigia/blob/main/docs/provenance.md)
and [related research on real-time voice analysis in browsers](https://github.com/sai8951/sonivestigia/blob/main/docs/research.md).
