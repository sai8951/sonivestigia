# Phase 1 — Mono extraction

[← Back to README · Documentation](https://github.com/sai8951/sonivestigia/blob/main/README.md#documentation)

## Development history

The initial extraction used [Vox Picta commit `7fe4962390f608b3960740cad96ce957fd4cbb57`](https://github.com/sai8951/vox-picta/commit/7fe4962390f608b3960740cad96ce957fd4cbb57).
This snapshot identifies the original implementation even after the application
switches to Mono. It is only needed for historical comparisons.

Keep that checkout read-only. Use its measurements to investigate regressions.
Neither old numerical results nor old paintings are acceptance criteria.

## Application trial

[Vox Picta 91372c2](https://github.com/sai8951/vox-picta/commit/91372c2)
used the public EventStream API from Sonivestigia 7a21f8a in cool, pure,
pitch and whisper-off modes. The final application change at 222f02a
updated the sample WebP only.

- On desktop, two private recordings in four modes produced identical
  event lists, drawing commands and PNG bytes for single pushes and
  997-sample chunks. Three synthetic cases per mode also matched the
  preceding application pipeline in the migration checks.
- The browser build produced 23 events for the Happy Birthday sample.
  The full-resolution PNG matched the archived original byte for byte.
  This observation does not imply identical output for all inputs or versions.
- The application author confirmed operation in Chrome on an iPhone over
  local HTTPS. This was a functional check. No device timing, memory or
  network trace was collected. Safari and Android remain unverified.

## Acceptance and sequence

1. Measure the original Analyzer in fresh native and Pyodide processes before extraction.
2. Extract the integer-clock resampler and frame constants into Core. Keep the fused
   frame analysis in Mono. Its windowed spectrum and zero-padded YIN correlation
   use different inputs. Splitting them into a common FFT would change the signal.
3. Extract Mono measurements and events. Test against known signals. Require
   identical results including NaN locations within a fixed version, runtime,
   settings and PCM across repeated runs and arbitrary chunk boundaries.
4. Isolate remaining contour edge correction and phrase handling from painting.
   Keep raw measurements separate from application masks. Verify event boundaries,
   continuous-voice memory and stopping latency before exposing online events.
5. Check wheel installation, load time and size, API documentation and provenance
   before MIT publication. Defer Texture and Poly APIs until they have consumers.
6. During Vox Picta integration pin Sonivestigia, test repeat paintings within
   that version and measure real smartphone capture through final rendering.

At every stage rerun synthetic accuracy tests and both runtime profiles. Record
the reason, numerical effects, timing and memory impact of design changes.
Investigate regressions before proceeding. Retain only overlap, resampling state,
recent history and bounded batches in callback mode. Callers must release blocks.

## Profiles

Run from the repository root with Python 3.10+, NumPy and Node.
The optional `vox_picta` baseline expects the historical snapshot above
at `../vox-picta`. Use a separate benchmarking workspace for that comparison.
The integrated development branch no longer has the original analysis modules.
For Pyodide, use the sibling Vox Picta local `dist/runtime/pyodide` bundle. Set PYTHON to the native interpreter.

    mkdir -p results
    sh benchmarks/run.sh vox_picta > results/reference.jsonl
    sh benchmarks/run.sh sonivestigia > results/candidate.jsonl

Each fresh process pushes a repeated 220 Hz sine at 48 kHz with whisper enabled
and retention off. Durations are 5, 15, 30 and 60 minutes. The 10 ms workload
measures throughput, push percentiles, first output in audio time, process peak
RSS (including host and instrumentation), and linear memory capacity before and
after analysis. The profiler keeps one float64 duration per push. Runtime startup,
NumPy import and analysis import are separate. Source and gzip sizes cover the
imported analysis modules only. They exclude runtime assets and wheel metadata.
Local Node timings exclude network, microphone and browser scheduling.

The capture profile replays 8192-sample transfers and a final partial block
using a simulated worker clock. Report first callback, fraction emitted before
stop, queue delay, finish alone and stop-to-completion including the partial
block. The analyzer is already loaded. This excludes transfer overhead,
event processing and rendering. Do not interpret total CPU time as stop latency.

For recording-to-art workflows prioritize queue growth and time remaining at stop.
First callback is diagnostic only. Keep the 32-frame batch unless device measurements
justify a different throughput/latency tradeoff. Test finalization even when no
full batch has been delivered. The accuracy profile checks 110/220/440 Hz and
silence at two rates, with and without whisper, and compares repeated runs and
different input partitions within each runtime.

## Whisper continuation across commit boundaries

A rolling window can lose earlier resonance motion when it drops its left
context. Requiring a fresh onset in the next window clipped a vowel-to-whisper
transition at frame 128 even though the preceding window detected it through
frame 135. The onset thresholds and window sizes remain unchanged.

For an open event, retain the absolute bounds of the contiguous unpitched
run crossing the commit boundary. Restore this evidence once in the next
window, stopping at silence or periodic evidence in the uncommitted tail.
Never extend the run beyond its previously detected end without fresh
evidence. This uses two indices, retains no additional frame arrays and
leaves already delivered contours unchanged. A future window can still
differ from offline analysis when no earlier window detected a run.

## Initial extraction decisions

- Move constants and resampling into Core to share the clock without caching
  spectra. Mono keeps the original batch computation and five-frame whisper
  history. No new transforms or frame copies were introduced by the split.
- Expose analyze(samples, sample_rate, whisper=...) for finite mono PCM so
  callers can supply the device rate without a file decoder. Source audio
  adapters and rendering remain outside the dependency graph.
- Import event functions from mono for offline use. This adds module import
  work but no event processing during push. Recheck startup and throughput
  against the local reference profiles before optimizing.

## Streaming events

EventStream uses Analyzer with retention disabled. The clock and boundaries
are absolute frame indices with an exclusive stop. Multiply by 256 / 22050
for seconds. The last hop may extend past the original PCM duration.

A batch ending in 22 inactive frames closes the phrase. Otherwise, every 128
frames a rolling window commits decisions with 64 frames of lookahead and
up to 64 frames of earlier context. This bounds work at stop and avoids
waiting for a pause to detect legato. A boundary can wait roughly 0.74 to
2.23 seconds of analyzed audio, plus capture and frame buffering. A note
crossing a window stays open as one Event. End of input flushes any remainder.
The rolling detector can differ from full-recording analysis, particularly
for long unpitched passages whose resonance statistics vary over time.
Within a fixed configuration caller partitioning does not select the windows.

The optional contour callback runs before the corresponding event closes.
Use absolute indices to associate parts with events. Each part owns its
arrays, so keeping it does not retain other frames. Pitch and trend use
semitones relative to 220 Hz, vibrato is a semitone displacement. Unpitched
regions use NaN for pitch and trend and zero vibrato. Interpolation across
short gaps is for contour continuity and is not evidence of voicing.

Run each profile in separate processes with the same environment as above.

    sh benchmarks/events.sh native > results/events-native.jsonl
    sh benchmarks/events.sh wasm > results/events-wasm.jsonl

Both use 48 kHz, whisper mode, synchronous counting callbacks, a 220 Hz
tone and 8192-sample transfers. Sparse pauses last a third of a second every
ten seconds. Timing starts just before pushing the last block and includes
all remaining callbacks through finish. RSS includes the host, NumPy and
signal generator. Linear memory is capacity, not live allocation. The frame
counter samples retained history after push (up to 224 frames), excluding
temporary workspace during a commit (up to 256 input frames).

### Callback contract

Subscribe to any nonempty subset. The original positional event handler is
still supported. Use keyword arguments for the other two handlers. Delivery
is synchronous on the calling thread. Do not reenter the stream from a
callback. Call finish once after the final push to drain the stream.

All indices start at zero and count hops of 256 samples at 22050 Hz,
regardless of input rate or PCM chunk boundaries. Intervals exclude the stop.

- `on_features(first, batch)` receives an AcousticFeatures batch covering
  `[first, first + len(batch.time_s))`. Every frame appears once in order,
  including silence. These are raw measurements before unpitched masking.
  Times are absolute seconds. The batch's duration_s is the absolute end of
  the covered interval, clipped to the resampled audio length at the tail.
  Subtract time_s[0] for the batch duration. F1/F2 require whisper mode.
- `on_contour(part)` covers `[part.first, part.first + len(part.pitch))`.
  Parts are ordered, nonoverlapping and can skip rests. A part may span
  multiple earlier feature batches. For global frame k, use k - first in
  the containing feature batch and k - part.first in the containing part.
- `on_event(event)` fires once per closed event, in time order. All subscribed
  features for a part precede it. All parts of an event precede that event.
  Lookahead can deliver later features before earlier events close. There is
  no one-to-one relationship between pushes, batches, parts or events.

Callback arrays remain valid after return, subsequent pushes, finish and
stream destruction. Keep a reference for read access. Copy before editing.
Do not override NumPy write protection or mutate backing storage. Numeric
feature rows share the analyzer's fresh batch allocation. Keeping even a
single row can retain its whole batch. Time and boolean arrays are generated
separately. A contour owns its output arrays without retaining the surrounding
analysis window. Event metadata contains no arrays. Caller caches, queues and
saved outputs can grow with recording duration and are excluded from the
library's bounded-memory guarantee.

All subscriptions share one analysis pass. Features alone bypass the event
window. Without a contour consumer the stream skips motion separation.
The event benchmark enables all three callbacks and discards their output
after counting. For local recording validation with FFmpeg on PATH run

    PYTHONPATH=src python -B benchmarks/recordings.py ../vox-picta/recordings/*.ogg ../vox-picta/recordings/*.mp4 > results/recordings.jsonl
