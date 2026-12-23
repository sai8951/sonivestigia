# Sonivestigia

**Tracing the footprints of sound.**

Sonivestigia tracks pitch, energy and spectral features in mono audio using NumPy.
Analyze a recording as a single array or stream audio in blocks to follow
a voice across frames, pitch contours and vocal events. The same code runs
in Python and in the browser with Pyodide.

## Installation

Requires Python 3.10+ and NumPy 1.23+. NumPy is the only runtime dependency.

Install from PyPI in your virtual environment:

```bash
pip install sonivestigia
```

## Quick start

Estimate the pitch of a one-second, 220 Hz tone. For your own recording,
pass a one-dimensional array of floating-point mono samples and its sample rate in Hz.

```python
import numpy as np
from sonivestigia.mono import analyze

t = np.arange(48000) / 48000
f = analyze(0.2 * np.sin(2 * np.pi * 220 * t), sample_rate=48000)
print(np.nanmedian(f.f0_hz))  # approximately 220 Hz
```

Each value in `f.f0_hz` represents one frame. Frames without a pitch estimate
contain `NaN`, which `np.nanmedian` skips.

## Documentation

### Usage

- [Texture API (in development)](https://github.com/sai8951/sonivestigia/blob/dev/v020/docs/texture-api.md) and [mixture example](https://github.com/sai8951/sonivestigia/blob/dev/v020/examples/texture.py)
- [Streaming guide](https://github.com/sai8951/sonivestigia/blob/main/docs/streaming.md) and [runnable example](https://github.com/sai8951/sonivestigia/blob/main/examples/mono.py)
- [API reference](https://github.com/sai8951/sonivestigia/blob/main/docs/api.md)

### Project

- [Project background and applications](https://github.com/sai8951/sonivestigia/blob/main/docs/project.md)
- [Development roadmap](https://github.com/sai8951/sonivestigia/blob/main/docs/roadmap.md)
- [Related research](https://github.com/sai8951/sonivestigia/blob/main/docs/research.md)
- [Foundational references and third-party notices](https://github.com/sai8951/sonivestigia/blob/main/docs/provenance.md)

### Validation

- [Phase 1 validation plan and benchmark methods](https://github.com/sai8951/sonivestigia/blob/main/docs/phase1.md)
- [Validation results for 0.1.0](https://github.com/sai8951/sonivestigia/blob/main/docs/validation-0.1.0.md)

### Development & Releases

- [Release notes and limitations for 0.1.0](https://github.com/sai8951/sonivestigia/blob/main/docs/0.1.0.md)
- [Release checklist](https://github.com/sai8951/sonivestigia/blob/main/docs/release.md)
- [Publishing to PyPI](https://github.com/sai8951/sonivestigia/blob/main/docs/publishing.md)

## Citation

For research use, cite Sayaka Iwano, *Sonivestigia* (software), the version
used and the [source repository](https://github.com/sai8951/sonivestigia).
For development builds include the exact commit. See [CITATION.cff](https://github.com/sai8951/sonivestigia/blob/main/CITATION.cff).

## License

Released under the [MIT License](https://github.com/sai8951/sonivestigia/blob/main/LICENSE).
