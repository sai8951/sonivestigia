# Omnia API

[← README](../README.md#documentation) · [Runnable example](../examples/omnia.py) · [Independent synthetic evaluation](omnia-independent-result.md)

[Core](api.md#input-and-clock) supplies the clock and resampler.
[Mono](api.md#public-names-in-sonivestigiamono) follows a single dominant
voice, its pitch, vibrato and vocal events.

Use `sonivestigia.omnia` to follow the acoustic texture of any sound,
including overlapping sources, noise, speech and music. It measures the
combined signal in one channel. Mix channels upstream. An attack marks
a sudden level rise in the mixture. It has no source identity, duration
or vocal interpretation. A gradual change can be visible in the spectrum
without triggering an attack.

Omnia weights the centroid by power and measures spectral change as
half the L1 distance between normalized power spectra. Mono uses magnitude
weighting for its centroid and flux.

Omnia requires Sonivestigia 0.2.0 or later. See
[installation and upgrades](../README.md#installation). If the import
fails, run `python -m pip show sonivestigia` in the environment running your code
and check the version and installation path.

## What you control

Supply a fixed input rate in Hz and select outputs. For streaming, supply
a callback and choose how many samples to push at once. Block size affects
delivery timing. Frame spacing, band edges, windows, power floor, scoring
history, detection threshold and peak suppression are fixed. There is no
sensitivity, frequency-range or source-selection argument.

The caller decodes files, selects channels or mixes them to one signal,
and handles calibration and any optional filtering. Omnia resamples that
signal, measures it and timestamps the results. The application decides
how to group peaks, use background patterns or display measurements.
The library leaves source separation and denoising to external tools.

## Interpret attacks

- A small sound in a quiet passage can produce a large relative rise.
  A loud sustained sound can produce no attacks. Level depends on input
  gain. Score is neither a probability nor a measure of perceived loudness.
- The short window spans about 23 ms. At 20 Hz one cycle lasts 50 ms.
  Even at constant amplitude, different parts of the cycle can yield
  different measured power. Beats and mixtures can produce similar rises.
- The first qualifying peak wins. A stronger peak three hops later
  (about 35 ms) is suppressed. Accepted peaks are at least five hops
  (about 58 ms) apart. Inspect score and level for additional context.
- The first frame has zero rise. Startup uses the available history.
  Recorder startup gaps and decoder handling of AAC priming can shift
  the first rise. Times are relative to the supplied PCM. Check the
  decoded waveform and time origin before interpreting a peak as the
  start of speech. See the [startup checks](omnia-validation.md#pcm-contract-check-and-disposition).
  Avoid discarding a fixed initial interval without checking the input.
- Frame centers can precede a physical onset. Delivery requires right
  context. An attack has no offset partner. Track level and band power
  to inspect fading or stopping, including changes beneath other sounds.

See [low-frequency controls](omnia-low-frequency.md) and
[periodic mixtures](omnia-periodic.md) for examples and limits.

The [independent synthetic evaluation](omnia-independent-result.md)
passed the frozen attack and control criteria. The separate
[25-recording exploratory review](omnia-validation.md#exploratory-review-of-25-recordings)
characterizes behavior without annotated onset accuracy or listener agreement.

## Analyze a recording

The sample below generates one second of mono audio. Replace `x` with
your decoded samples and `rate` with their actual sample rate. Omitting
the rate assumes 22,050 Hz, which gives incorrect times and frequencies
for audio recorded at another rate.

```python
import numpy as np
from sonivestigia import omnia

rate = 48000
x = np.zeros(rate)
x[12000:14000] = np.random.default_rng(7).normal(0, .1, 2000)
f = omnia.analyze(x, rate, outputs=["level", "band_share", "attack_frames"])
print(f.attack_times_s.round(3))  # [0.244] seconds
print(f.band_share[f.level.argmax()])  # eight power fractions at peak level
```

`analyze(samples, sample_rate=22050, *, outputs=None) -> Frames` collects
all requested rows for a nonempty recording. Input is finite 1-D real PCM
at a fixed positive integer rate in Hz. Samples are cast to float32 without
normalization. Scale integer PCM relative to full scale before analysis.
For example, divide signed 16-bit values by 32768. File decoding and channel
mixing are up to the caller.

## Stream selected measurements

Run this example on its own to process the same burst in blocks. Create
one stream for the entire recording so the detector keeps its history
across blocks.

```python
import numpy as np
from sonivestigia import omnia

def analyze_blocks(blocks, rate):
    def report(batch):
        for t in batch.attack_times_s:
            print(f"Attack at {t:.3f} s")

    stream = omnia.Stream(sample_rate=rate, outputs="attack_frames", on_frames=report)
    for block in blocks:
        stream.push(block)
    stream.finish()

x = np.zeros(48000)
x[12000:14000] = np.random.default_rng(7).normal(0, .1, 2000)
blocks = (x[i:i+4096] for i in range(0, len(x), 4096))
analyze_blocks(blocks, 48000)  # Attack at 0.244 s
```

`Stream(sample_rate=22050, *, on_frames, outputs=None)` calls
`on_frames(batch)` synchronously during `push(samples)` and `finish()`.
Both methods return None. Empty pushes do nothing. Call finish exactly
once to flush a partial hop and confirm the last peak. An empty stream
delivers no batches. Calls after closing or from within the callback raise
RuntimeError. If analysis or the callback fails, discard the stream.

Batches cover consecutive frame ranges, including silent frames and
ranges with no attacks. Batch sizes can vary. A stream keeps bounded
history at a fixed rate. Arrays delivered in a batch remain valid after
return. Retaining them consumes caller memory. Stored output arrays are
read-only. Copy before editing.

## Select outputs

Both entry points accept one name, a nonempty iterable of names, or None
for all. Unknown names raise ValueError. Unselected fields are None.
Attack-only requests skip the FFT. Spectral-only requests skip the entire
short-window detector. Request `attack_frames` to get frame indices.
Read `attack_times_s` for their times in seconds. It is a computed property
and cannot be passed to `outputs`. An empty array means no attacks were
detected. If you omitted `attack_frames` from a selection, both fields
are `None`.

Each `Frames` object has integer `first`, `count` and input `sample_rate`.
The absolute frame index of local row j is first + j. The computed
`time_s` array gives center times in seconds. Dense outputs are float64
vectors of length count except the two band matrices.

| Output name | Meaning |
| --- | --- |
| `level` | Square root of Hann-weighted mean square, linear amplitude |
| `band_power` | Integrated power per band, shape (count, 8), sum equals level squared |
| `band_share` | Fraction of total power per band, shape (count, 8) |
| `centroid_hz` | Power-weighted mean frequency in Hz |
| `flatness` | Geometric / arithmetic mean of normalized bin power with 1e-15 added |
| `change` | Spectral redistribution from the preceding frame, 0 to 1 |
| `rise_db` | Positive change in short-window power in dB per hop |
| `score` | Rise above its recent median divided by max(1 dB, median absolute deviation), clipped at zero |
| `attack_frames` | Absolute int64 frame indices in this batch, possibly empty. `attack_times_s` converts them to seconds |

The spectral path uses a 1,024-sample periodic Hann window. The power
normalization divides by the sum of squared window weights.
`BAND_EDGES_HZ` is (0, 125, 250, 500, 1000, 2000, 4000, 8000, 11025).
Assign bins by center, including each lower edge and the final Nyquist
bin. Interpret results within the original recording bandwidth. At power
≤ 1e-12, shares, centroid and flatness are NaN. Level and band power
remain measured. Change is zero on the first frame and across silence.

The short path measures power directly over 512 samples with a periodic
Hann window. The dB floor is 1e-12 in power. Rise starts at zero. The
score uses up to 43 previous rises, with zero score on inactive frames.
Accept a peak above 5, strictly above its left neighbor and at least as
high as its right neighbor. Missing neighbors have zero score. Suppress
the following four hops. These fixed settings can miss soft attacks
and closely spaced pairs. They do not classify sounds.

Both paths center frame i at 256i / 22050 seconds after resampling.
Zero-pad both edges. Emit one row for every center before the resampled
end. One future short score fits within the long window. Delivery needs
512 samples of right context (23.22 ms) plus any resampling, input block
and processing delays. This delay is independent of the reported timestamp.
