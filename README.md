# Sonivestigia

**Tracing the footprints of sound.**

Sonivestigia measures how sound changes over time. Analyze an array or
stream blocks of audio with NumPy in Python or in the browser with Pyodide.

- **Core** provides resampling and a shared frame clock.
- **Mono** follows a single dominant voice through pitch, vibrato and vocal events.
- **Omnia** (in development for 0.2.0) measures energy, spectral texture
  and sudden rises in any single-channel mixture. Applications decide which
  sounds matter.

## Installation

Requires Python 3.10+ and NumPy 1.23+. NumPy is the only runtime dependency.

Install the published package in your virtual environment. Version 0.1.0 includes Core and Mono.

```bash
pip install sonivestigia
```

To try Omnia, use a separate environment and run `pip install -e .` from
a checkout of [dev/v020](https://github.com/sai8951/sonivestigia/tree/dev/v020).
This development checkout still reports version 0.1.0. Record the commit
when sharing results.

## Quick start

### Core

Decode the recording, select or mix channels and scale samples to floating
point before analysis. Mono and Omnia resample automatically. Use Core
directly when you need the common frame spacing.

```python
from sonivestigia.core import HOP_SECONDS

print(round(HOP_SECONDS * 1000, 2))  # 11.61 ms between frame centers
```

### Mono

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

### Omnia (development checkout)

Measure a short burst in a quiet recording. Request only its level and
the times of sudden rises.

```python
import numpy as np
from sonivestigia import omnia

x = np.zeros(48000)
x[12000:14000] = np.random.default_rng(7).normal(0, .1, 2000)
f = omnia.analyze(x, sample_rate=48000, outputs=["level", "attack_frames"])
print(f.attack_times_s)
```

An attack marks a relative rise in the mixture. A quiet sound or a
sustained low tone can trigger one. Counts do not identify sources or
tell you when a sound ended.

## Documentation

### Usage

- **Core** — [Input, frame clock and resampling](https://github.com/sai8951/sonivestigia/blob/main/docs/api.md#input-and-clock)
- **Mono** — [API](https://github.com/sai8951/sonivestigia/blob/main/docs/api.md#public-names-in-sonivestigiamono) · [Streaming guide](https://github.com/sai8951/sonivestigia/blob/dev/v020/docs/streaming.md) · [Example](https://github.com/sai8951/sonivestigia/blob/main/examples/mono.py)
- **Omnia** (in development) — [API](https://github.com/sai8951/sonivestigia/blob/dev/v020/docs/omnia-api.md) · [Example](https://github.com/sai8951/sonivestigia/blob/dev/v020/examples/omnia.py)

### Project

- [Project background and applications](https://github.com/sai8951/sonivestigia/blob/main/docs/project.md)
- [Development roadmap](https://github.com/sai8951/sonivestigia/blob/dev/v020/docs/roadmap.md)
- [Related research](https://github.com/sai8951/sonivestigia/blob/main/docs/research.md)
- [Foundational references and third-party notices](https://github.com/sai8951/sonivestigia/blob/main/docs/provenance.md)

### Validation

- **Core and Mono** — [Phase 1 validation plan and benchmark methods](https://github.com/sai8951/sonivestigia/blob/main/docs/phase1.md)
- [Validation results for 0.1.0](https://github.com/sai8951/sonivestigia/blob/main/docs/validation-0.1.0.md)
- **Omnia** — [Development results](https://github.com/sai8951/sonivestigia/blob/dev/v020/docs/omnia-validation.md) and [streaming measurements](https://github.com/sai8951/sonivestigia/blob/dev/v020/docs/omnia-stream.md)
- [Independent evaluation protocol and pass criteria](https://github.com/sai8951/sonivestigia/blob/dev/v020/docs/omnia-evaluation.md) · [Development rehearsal](https://github.com/sai8951/sonivestigia/blob/dev/v020/docs/omnia-rehearsal.md)
- [Window comparison](https://github.com/sai8951/sonivestigia/blob/dev/v020/docs/omnia-windows.md), [low-frequency limits](https://github.com/sai8951/sonivestigia/blob/dev/v020/docs/omnia-low-frequency.md) and [periodic mixtures](https://github.com/sai8951/sonivestigia/blob/dev/v020/docs/omnia-periodic.md)

### Development & Releases

- **Core and Mono** — [Release notes and limitations for 0.1.0](https://github.com/sai8951/sonivestigia/blob/main/docs/0.1.0.md)
- [0.1.0 release checklist](https://github.com/sai8951/sonivestigia/blob/main/docs/release.md)
- **Omnia** — [0.2.0 release checklist and upgrade notes](https://github.com/sai8951/sonivestigia/blob/dev/v020/docs/release-0.2.0.md) and [functional scope](https://github.com/sai8951/sonivestigia/blob/dev/v020/docs/omnia-scope.md)
- [Omnia research plan](https://github.com/sai8951/sonivestigia/blob/dev/v020/docs/omnia.md) and [future measurements](https://github.com/sai8951/sonivestigia/blob/dev/v020/docs/omnia-descriptors.md)
- [Publishing to PyPI](https://github.com/sai8951/sonivestigia/blob/main/docs/publishing.md)

## Citation

For research use, cite Sayaka Iwano, *Sonivestigia* (software), the version
used and the [source repository](https://github.com/sai8951/sonivestigia).
For development builds include the exact commit. See [CITATION.cff](https://github.com/sai8951/sonivestigia/blob/main/CITATION.cff).

## License

Released under the [MIT License](https://github.com/sai8951/sonivestigia/blob/main/LICENSE).
