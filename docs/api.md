# Sonivestigia Core and Mono API

[← Back to README · Documentation](../README.md#documentation) · [Omnia API](omnia-api.md)

Core and Mono retain the 0.1.0 interface in 0.2.0. Omnia is a separate
module for mixture measurements. See the [0.2.0 upgrade review](upgrade-0.2.0.md)
for installed-package compatibility and the [Omnia API](omnia-api.md)
for its batch and streaming contracts.

## Input and clock

Use finite 1-D mono PCM at a fixed positive integer rate in Hz. Convert
integer audio to floating point relative to full scale before analysis
(e.g. signed 16-bit samples divided by 32768). The analyzer casts to float32
without amplitude normalization. Decode files and mix channels upstream.

`sonivestigia.core` exports `SAMPLE_RATE` (22050 Hz), `FRAME_LENGTH` (1024
samples, 46.44 ms), `HOP_LENGTH` (256 samples, 11.61 ms),
`HOP_SECONDS` (HOP_LENGTH / SAMPLE_RATE) and
`Resampler(rate, target=22050)`. Call `push(samples, final=False)` with
successive mono arrays and set final on the last call to drain the delayed
tail. Equal rates pass the input through. Other rates use a 32-tap windowed
sinc with up to 1024 phases. Frame centers start at time zero with zero
padding at the edges. A final partial hop counts as a frame.

## Public names in sonivestigia.mono

| Entry point | Behavior |
| --- | --- |
| `analyze(samples, sample_rate=22050, *, whisper=False)` | Return all aligned AcousticFeatures for a nonempty signal. |
| `Analyzer(rate=22050, debug=False, on_frames=None, *, retain_features=True, whisper=False)` | Push PCM with `push(samples)`. Call `finish()` once for AcousticFeatures or None when retention is disabled. |
| `EventStream(on_event=None, *, rate=22050, whisper=False, include_unpitched=True, debug=False, on_features=None, on_contour=None)` | Same push and finish sequence. At least one handler is required. Results arrive synchronously, finish returns None. |
| `detect_events(f, pitch=None, unpitched=None)` | Return ordered Event objects. Optional pitch is in semitones, unpitched is a frame mask. The default uses voiced evidence only. |
| `unpitched_frames(f)` | Boolean articulation mask. All false without resonance measurements. |
| `clean_pitch(f)` | Correct short octave jumps and interpolate gaps in semitones relative to 220 Hz. Returns zeros without valid F0. Use voiced for evidence. |
| `separate_motion(pitch)` | On a nonempty event track in semitones, return trend and vibrato displacement in semitones. Fewer than 24 frames gives zero vibrato. The correlation search targets roughly 3.3–9.6 Hz. |

Empty streams, nonfinite or multidimensional PCM, repeated finish and push
after finish raise ValueError. Use a fresh instance per recording.
Analyzer emits up to 32 frames per batch via `on_frames(block)`, a float32
matrix with frames in columns. Rows follow the order below from f0_hz through
voiced, then optional resonance and debug rows. Treat this matrix as read-only.
For named data and enforced read-only arrays use EventStream.

## AcousticFeatures

`duration_s` is the end time in seconds. `time_s` contains absolute frame
centers in seconds. `nbytes` sums array sizes, excluding Python overhead.
Unavailable optional arrays are None.

| Field | Unit and interpretation |
| --- | --- |
| f0_hz | Estimated fundamental in Hz, NaN for rejected or absent pitch |
| rms | Linear root mean square over the central 512 samples |
| spectral_centroid_hz | Hann-windowed magnitude centroid in Hz, NaN for zero spectrum |
| confidence | Dimensionless periodicity score, normally 1 minus the normalized YIN minimum. Can survive pitch rejection. No separate periodicity array or calibrated probability. |
| flux | Sum of positive changes in normalized spectral magnitude per hop |
| harmonic | Power fraction within 35 Hz of positive harmonics of the candidate pitch |
| voice_band | Power fraction strictly between 120 and 4200 Hz |
| flatness | Dimensionless geometric-to-arithmetic power ratio with numerical flooring |
| voiced | Boolean periodic voice decision, encoded as 0/1 in on_frames |
| f1_hz, f2_hz | Whisper-only envelope peak estimates in Hz, NaN when absent |
| minimum, maximum | Debug-only linear PCM extrema over the hop starting at the frame center |

## Events, thresholds and limitations

`Event(first, stop, linked=False)` uses absolute zero-based frame bounds,
with stop excluded. `region` is the corresponding slice. Linked means
continuity with the previous note. `Contour(first, pitch, trend, vibrato,
unpitched)` uses the same clock. Pitch and trend are semitones relative to
220 Hz, vibrato is displacement in semitones. Unpitched frames carry NaN
pitch and trend, zero vibrato and a true mask. See the
[callback contract](phase1.md#callback-contract) for ordering and memory ownership.

Current internal thresholds are fixed and can change between versions.

- RMS below 0.001 skips YIN. Its F0 range is 65.4064–2093.005 Hz.
  Local minima below 0.16 take priority over fallback candidates below 0.52.
  Confidence at least 0.84 qualifies as reliable. Joint energy, harmonic,
  flatness and band tests can also admit rough or strained voices.
- Whisper mode can revise low-confidence pitch using spectral support and
  five frames of history. F1 searches 200–1050 Hz. F2 must exceed both
  800 Hz and F1 + 330 Hz and cannot exceed 3200 Hz. These broad peaks
  do not establish phoneme identity or precise vocal tract formants.
- Unpitched candidates need RMS at least 0.001, band fraction above 0.72,
  flatness below 0.21 and two finite peaks. Runs require at least 14
  candidates, articulation and changing resonances. Silence alone does not qualify.
- Event evidence gaps over 92 ms or intervening RMS below 0.0006 normally
  split runs. Sustained resonance can bridge gaps up to 20 hops in whisper
  mode. Attacks and pitch steps can also split a run.
- Single-F0 analysis assumes one dominant voice. Accompaniment, overlapping
  voices and noise can yield false estimates. Streaming uses bounded context
  and may differ from offline detection. Callback selection does not change
  the frame clock. Holding all results grows memory with duration.

## EventStream options and status

With `whisper=True`, set `include_unpitched=False` to keep formants and
breathy pitch detection while using only voiced evidence for events.
The default includes articulated unpitched runs when whisper analysis is
enabled. The option has no effect with `whisper=False`.
`debug=True` includes per-frame minimum and maximum in feature callbacks.
Read-only `duration_s` counts processed resampled PCM in seconds, excluding
frame padding. Call finish to drain resampling delay. `silent` is true
until a nonzero input sample is received, independent of voice detection.
