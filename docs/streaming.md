# Streaming audio analysis

[← Back to README · Documentation](https://github.com/sai8951/sonivestigia/blob/main/README.md#documentation)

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

## Analyzing audio blocks

Pass a sequence of one-dimensional mono PCM arrays to the analyzer.
Use the same sample rate for every block. For input scaling and frame timing,
see the [API reference](https://github.com/sai8951/sonivestigia/blob/main/docs/api.md).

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
