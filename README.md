# Sonivestigia

**Tracing the footprints of sound.**

Sonivestigia measures how sound changes over time. Analyze a recording
or stream audio in blocks using Python and NumPy, including in a browser
with Pyodide.

- **Core** resamples audio and sets the time between measurements.
- **Mono** tracks the pitch, vibrato and vocal events of one dominant voice.
- **Omnia** tracks energy, spectral changes and sudden rises in level
  across a whole mixture, even when several sounds overlap.

## Installation

Requires Python 3.10+ and NumPy 1.23+. NumPy is the only runtime dependency.

Install Sonivestigia in your virtual environment.

```bash
pip install sonivestigia
```

Omnia requires version 0.2.0 or later. Check your installed version with
`pip show sonivestigia`. To upgrade, run `pip install --upgrade sonivestigia`.
Existing Core and Mono code works with 0.2.0 without changes.

## Quick start

Each example runs on its own without an audio file.

### Core

Both analyzers resample audio automatically. Core tells you how far apart
their measurements are in time.

```python
from sonivestigia.core import HOP_SECONDS

print(round(HOP_SECONDS * 1000, 2))  # 11.61 ms between frame centers
```

For your own recording, decode the file first. Pass a one-dimensional
NumPy array of finite, floating-point audio samples and the original
sample rate in Hz. Select one channel or mix down stereo audio. For
signed 16-bit samples, divide by 32768 to scale them to about −1 to 1.

### Mono

Estimate the pitch of a one-second, 220 Hz tone.

```python
import numpy as np
from sonivestigia.mono import analyze

t = np.arange(48000) / 48000
f = analyze(0.2 * np.sin(2 * np.pi * 220 * t), sample_rate=48000)
print(np.nanmedian(f.f0_hz))  # approximately 220 Hz
```

Each value in `f.f0_hz` represents one frame. Frames without a pitch estimate
contain `NaN`, which `np.nanmedian` skips.

### Omnia

Generate a short burst starting at 0.25 seconds. Request the level of
each frame and the indices of sudden rises, called attacks.

```python
import numpy as np
from sonivestigia import omnia

x = np.zeros(48000)
x[12000:14000] = np.random.default_rng(7).normal(0, .1, 2000)
f = omnia.analyze(x, sample_rate=48000, outputs=["level", "attack_frames"])
print(f.attack_times_s.round(3))  # [0.244] seconds
```

`attack_times_s` converts the selected frame indices to seconds. A frame
covers a short interval, so its center can fall just before the burst.

An attack marks a relative rise in the mixture. A quiet sound, a steady
low tone or two tones beating together can trigger one. A louder sound
within about 46 ms can go undetected. Counting attacks
cannot tell you how many sources played or when each sound ended.
See [how to interpret attacks](https://github.com/sai8951/sonivestigia/blob/dev/v020/docs/omnia-api.md#interpret-attacks).

## Documentation

### Usage

- **Core** — [Input, frame clock and resampling](https://github.com/sai8951/sonivestigia/blob/main/docs/api.md#input-and-clock)
- **Mono** — [API](https://github.com/sai8951/sonivestigia/blob/main/docs/api.md#public-names-in-sonivestigiamono) · [Streaming guide](https://github.com/sai8951/sonivestigia/blob/dev/v020/docs/streaming.md) · [Example](https://github.com/sai8951/sonivestigia/blob/main/examples/mono.py)
- **Omnia** — [API](https://github.com/sai8951/sonivestigia/blob/dev/v020/docs/omnia-api.md) · [Streaming guide](https://github.com/sai8951/sonivestigia/blob/dev/v020/docs/omnia-api.md#stream-selected-measurements) · [Example](https://github.com/sai8951/sonivestigia/blob/dev/v020/examples/omnia.py)

### Project

- [Project background and applications](https://github.com/sai8951/sonivestigia/blob/dev/v020/docs/project.md)
- [Development roadmap](https://github.com/sai8951/sonivestigia/blob/dev/v020/docs/roadmap.md)
- [Related research](https://github.com/sai8951/sonivestigia/blob/main/docs/research.md)
- [Foundational references and third-party notices](https://github.com/sai8951/sonivestigia/blob/main/docs/provenance.md)

### Validation

- **Core and Mono** — [Phase 1 validation plan and benchmark methods](https://github.com/sai8951/sonivestigia/blob/dev/v020/docs/phase1.md)
- [Validation results for 0.1.0](https://github.com/sai8951/sonivestigia/blob/main/docs/validation-0.1.0.md)
- **Omnia** — [Development results](https://github.com/sai8951/sonivestigia/blob/dev/v020/docs/omnia-validation.md) and [streaming measurements](https://github.com/sai8951/sonivestigia/blob/dev/v020/docs/omnia-stream.md)
- [Independent evaluation protocol and pass criteria](https://github.com/sai8951/sonivestigia/blob/dev/v020/docs/omnia-evaluation.md) · [Blank report](https://github.com/sai8951/sonivestigia/blob/dev/v020/docs/omnia-report.md) · [Development rehearsal](https://github.com/sai8951/sonivestigia/blob/dev/v020/docs/omnia-rehearsal.md)
- [Window comparison](https://github.com/sai8951/sonivestigia/blob/dev/v020/docs/omnia-windows.md), [low-frequency limits](https://github.com/sai8951/sonivestigia/blob/dev/v020/docs/omnia-low-frequency.md) and [periodic mixtures](https://github.com/sai8951/sonivestigia/blob/dev/v020/docs/omnia-periodic.md)

### Development & Releases

- **Core and Mono** — [Release notes and limitations for 0.1.0](https://github.com/sai8951/sonivestigia/blob/main/docs/0.1.0.md)
- [0.1.0 release checklist](https://github.com/sai8951/sonivestigia/blob/main/docs/release.md)
- **Core, Mono and Omnia** — [0.2.0 release checklist and upgrade notes](https://github.com/sai8951/sonivestigia/blob/dev/v020/docs/release-0.2.0.md) and [functional scope](https://github.com/sai8951/sonivestigia/blob/dev/v020/docs/omnia-scope.md)
- [Omnia research plan](https://github.com/sai8951/sonivestigia/blob/dev/v020/docs/omnia.md) and [future measurements](https://github.com/sai8951/sonivestigia/blob/dev/v020/docs/omnia-descriptors.md)
- [Publishing to PyPI](https://github.com/sai8951/sonivestigia/blob/main/docs/publishing.md)

## Citation

For research use, cite Sayaka Iwano, *Sonivestigia* (software), the version
used and the [source repository](https://github.com/sai8951/sonivestigia).
For development builds include the exact commit. See [CITATION.cff](https://github.com/sai8951/sonivestigia/blob/main/CITATION.cff).

## License

Released under the [MIT License](https://github.com/sai8951/sonivestigia/blob/main/LICENSE).
