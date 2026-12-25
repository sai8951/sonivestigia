# Sonivestigia

**Tracing the footprints of sound.**

Sonivestigia measures how sound changes over time. Analyze a recording
or stream audio in blocks using Python and NumPy, including in a browser
with Pyodide.

- **Core** resamples audio and sets the time between measurements.
- **Mono** tracks the pitch, vibrato and vocal events of one dominant voice.
- **Omnia** tracks energy, spectral changes and sudden rises in level
  across a whole mixture, even when several sounds overlap.

## In Practice

Sonivestigia originated as the acoustic analysis engine of [Vox Picta](https://github.com/sai8951/vox-picta), an experimental art and research project that transforms vocal performances into paintings.

Since 24 December 2026, Vox Picta has used Sonivestigia Mono 0.2.0 in production, both natively through its Python CLI and in the browser through Pyodide.

**[🎤 Try Vox Picta 🎨](https://sai8951.github.io/vox-picta/)**

No installation is required to experience Sonivestigia in action.

## Installation

Requires `Python 3.10+` and `NumPy 1.23+`.  
NumPy is the only runtime dependency.

Sonivestigia is available on [PyPI](https://pypi.org/project/sonivestigia/).
Install version 0.2.0 in your virtual environment.

```bash
python -m pip install sonivestigia==0.2.0
```

Omnia was introduced in 0.2.0. Check your installed version with
`python -m pip show sonivestigia`. To upgrade to 0.2.0, run
`python -m pip install --upgrade sonivestigia==0.2.0`.
Existing Core and Mono code works with 0.2.0 without changes. The
[upgrade and clean-install rehearsal](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/upgrade-0.2.0.md)
passed on the minimum supported and current native environments and
verified the wheel in Pyodide.

### Development environment

To develop Sonivestigia from source, create the dedicated
Conda environment from the repository root.

```bash
conda env create -f environment.yml
conda activate sonivestigia

python -m pip install --no-index --no-deps --no-build-isolation -e .
python -m pip check
```

The environment includes Python 3.13, NumPy, pytest,
and package build and distribution tools.

The editable installation allows changes to the source code
to take effect without reinstalling the package.

Run the regression tests:

```bash
python -m pytest -q
```

To update an existing development environment:

```bash
conda env update -n sonivestigia -f environment.yml
conda activate sonivestigia
python -m pip install --no-index --no-deps --no-build-isolation -e .
python -m pip check
```

The development environment was successfully reconstructed
from scratch on December 25, 2026, with Sonivestigia 0.2.0
and all 153 regression tests passing.

The Conda environment is intended for local development.
The supported Python and NumPy versions are defined in
`pyproject.toml` and tested separately in CI.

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
See [how to interpret attacks](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/omnia-api.md#interpret-attacks).

## Validation

Omnia 0.2.0 passed the frozen independent synthetic evaluation. It
comprised 780 generated clips in 20 seed groups across three input rates,
including 540 clips with 9,720 scheduled attacks and 240 control clips.

| Independent synthetic measurement | Result |
| --- | ---: |
| Pooled F1 | 0.999794 |
| Matched attacks | 9,716 / 9,720 |
| Median absolute timing error | 3.628 ms |
| False positives over 40 min of specified controls | 0 |

The four missed attacks were noise bursts at +10 dB SNR. See the
[independent report](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/omnia-independent-result.md)
for all conditions, limits and the frozen protocol.

A separate [exploratory review of 25 real recordings](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/omnia-validation.md#exploratory-review-of-25-recordings)
examined the behavior of measurements and attacks in practical inputs,
including startup and nearby sounds. No listener agreement or annotated
recording accuracy was measured. The synthetic results above apply to
their specified synthetic population. Low-frequency and periodic mixtures
can produce substantially more detections.

## Documentation

### Usage

- **Core** — [Input, frame clock and resampling](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/api.md#input-and-clock)
- **Mono** — [API](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/api.md#public-names-in-sonivestigiamono) · [Streaming guide](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/streaming.md) · [Example](https://github.com/sai8951/sonivestigia/blob/v0.2.0/examples/mono.py)
- **Omnia** — [API](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/omnia-api.md) · [Streaming guide](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/omnia-api.md#stream-selected-measurements) · [Example](https://github.com/sai8951/sonivestigia/blob/v0.2.0/examples/omnia.py)

### Project

- [Project background and applications](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/project.md)
- [Development roadmap](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/roadmap.md)
- [Related research](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/research.md)
- [Foundational references and third-party notices](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/provenance.md)

### Validation

- **Core and Mono** — [Phase 1 validation plan and benchmark methods](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/phase1.md)
- [Validation results for 0.1.0](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/validation-0.1.0.md)
- **Omnia** — [Release validation](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/validation-0.2.0.md), [development results](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/omnia-validation.md) and [streaming measurements](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/omnia-stream.md)
- [Independent evaluation results](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/omnia-independent-result.md) · [Frozen protocol](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/omnia-evaluation.md) · [Blank report](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/omnia-report.md) · [Development rehearsal](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/omnia-rehearsal.md) · [Execution record](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/omnia-run.md) · [Evidence preservation](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/omnia-evidence.md) · [Source separation review](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/omnia-separation.md)
- [Window comparison](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/omnia-windows.md), [low-frequency limits](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/omnia-low-frequency.md) and [periodic mixtures](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/omnia-periodic.md)

### Development & Releases

- [Changelog](https://github.com/sai8951/sonivestigia/blob/v0.2.0/CHANGELOG.md)

- **Core and Mono** — [Release notes and limitations for 0.1.0](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/0.1.0.md)
- [0.1.0 release checklist](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/release.md)
- **Core, Mono and Omnia** — [0.2.0 release checklist](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/release-0.2.0.md), [upgrade review](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/upgrade-0.2.0.md) and [functional scope](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/omnia-scope.md)
- [Omnia research plan](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/omnia.md) and [future measurements](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/omnia-descriptors.md)
- [Publishing to PyPI](https://github.com/sai8951/sonivestigia/blob/v0.2.0/docs/publishing.md)

## Citation

For research use, cite Sayaka Iwano, *Sonivestigia* (software), the version
used and the [source repository](https://github.com/sai8951/sonivestigia).
For development builds include the exact commit. See [CITATION.cff](https://github.com/sai8951/sonivestigia/blob/v0.2.0/CITATION.cff).

## License

Released under the [MIT License](https://github.com/sai8951/sonivestigia/blob/v0.2.0/LICENSE).
