# Omnia implementation checks for 0.2.0

[← Omnia API](omnia-api.md) · [Research plan](omnia.md) · [README](../README.md#documentation)

This historical development report established the 512-sample detector
and 1,024-sample descriptors on the development inputs. It used only
development seeds and the values selected at that stage. The separate
[independent synthetic evaluation](omnia-independent-result.md) later
passed the frozen configuration once, and the
[release verification](validation-0.2.0.md) records the installed-wheel
compatibility and runtime checks. The independent results are reported
separately from these development and exploratory observations.

## Implementation scope

The NumPy implementation exposes batch and synchronous streaming analysis
with selectable frame measurements and sparse attack indices. The two
paths share one resampled signal and a 256-sample hop. The public stream
returns named arrays and absolute indices. Attack-only analysis computes
weighted short-window power directly. Spectral-only analysis skips the
short-window detector. The modules share only Core infrastructure with
Mono. No rendering or source classification is involved.

## Acoustic and numerical validation

The [development grid](omnia-windows.md) contains 780 clips across
22,050, 44,100 and 48,000 Hz, with seeds 0–19. Compare the public batch
result for every clip against an independent window calculation using
FFT power for both lengths and the original batch peak picker. Native
Python reproduced all attack indices and all 22 dense columns within
relative tolerance 1e−5 and absolute tolerance 1e−7 including NaN masks.
Both implementations use the same Core resampler.

| Measurement | 512 experiment | Public API |
| --- | ---: | ---: |
| Precision / recall | .9994 / .9998 | .9994 / .9998 |
| F1 over 9,720 reference attacks | .9996 | .9996 |
| Median signed error (ms) | −1.00 | −1.00 |
| Median / p95 absolute error (ms) | 3.76 / 9.85 | 3.76 / 9.85 |
| False alarms per minute of controls | .05 | .05 |

The result demonstrates reproduction of a tuned synthetic experiment.
Real sounds can change at nearly constant level. For those transitions
inspect spectral change or band shares even when the detector is quiet.

The [streaming protocol](omnia-stream.md#numerical-checks) ran on
13 additional boundary and development fixtures with eight partitions
per runtime (104 public streams each). Batch and streaming arrays agreed
exactly within each runtime, including peak indices and silence masks.
Comparing native to Pyodide, maximum absolute difference across all
columns was 2.73e−12 and frame counts and peak lists agreed exactly.
The last partial hop was flushed. The detector and spectrum both assign
frame i to 256i / 22050 seconds.

## Cost and latency

Apple M4 Pro, native Python 3.13.18 / NumPy 2.5.5 and Node 24.24.0
with Pyodide 0.28.3 / Python 3.13.2 / NumPy 2.2.5. Measurements use
the [same replay procedure](omnia-stream.md#performance-protocol)
with all public outputs enabled. Each cell compares one warmed run per
mode. Small differences can reflect machine load. The single and dual
references are the benchmark prototypes. The public path includes
validation, callback delivery and a retained-state check.

| Runtime | Input Hz / samples | Audio | Single seconds | Dual prototype seconds | Public seconds | Public speed | Public p95 delay ms |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Native | 22050 / 256 | 1 min | .370 | .379 | .383 | 157× | 23.30 |
| Pyodide | 22050 / 256 | 1 min | .780 | .807 | .802 | 75× | 23.39 |
| Native | 48000 / 480 | 1 min | .503 | .510 | .512 | 117× | 33.09 |
| Pyodide | 48000 / 480 | 1 min | 1.048 | 1.070 | 1.054 | 57× | 33.19 |
| Native | 22050 / 2048 | 60 min | 4.287 | 4.488 | 4.464 | 807× | 104.60 |
| Pyodide | 22050 / 2048 | 60 min | 8.154 | 8.665 | 8.893 | 405× | 104.70 |

At 48 kHz / 480, single-window p95 was 44.70 ms native and 44.80 ms
under Pyodide. One future short score fits in the current long window,
saving one hop for joint delivery. The largest measured wall-time increase
over the dual prototype was about 2.6% and over the single prototype about
9.1%. Large input blocks improve throughput while adding buffering delay.
Delays model audio arrival plus measured processing, excluding microphone,
device and browser scheduling.

The hour replay returned 310,079 frames and 7,267 attacks in both runtimes.
At 1, 10 and 60 minutes, peak process RSS was 38.97 / 41.08 / 44.80 MiB
native and 238.84 / 238.88 / 239.05 MiB in Node. WebAssembly heap capacity
stayed at 41.56 MiB. Retained PCM stayed below 1,024 samples and history
at or below 43 rises. Peak RSS includes allocator and runtime overhead.
The native increase merits monitoring. The test discards output and does
not measure prolonged live capture or a client that stores every batch.

## Tests and compatibility

Thirty Omnia tests cover power conservation, known frequencies, noise,
silence, gain, timing, selection, branch skipping, input errors, stream
lifetime and development regressions. Separately, 91 existing tests and
the Mono accuracy checks on native Python and Pyodide passed. Mono and
Core sources match v0.1.0. Those checks establish backward compatibility
on the tested inputs only. Omnia quality is evaluated above.

## Reproduction

Run from the repository root with the test dependencies installed. The
Node commands use the sibling Pyodide runtime described in the streaming
protocol. Verification files contain the numerical arrays for comparison.

```sh
export PYTHONPATH=src
mkdir -p results
python -m pytest -q
python examples/omnia.py
python benchmarks/omnia_stream.py development
python benchmarks/omnia_stream.py public verify > results/omnia-native
node benchmarks/wasm.mjs sonivestigia omnia_stream public verify > results/omnia-wasm
python benchmarks/omnia_stream.py compare results/omnia-native results/omnia-wasm
python benchmarks/accuracy.py sonivestigia
node benchmarks/wasm.mjs sonivestigia accuracy
```

For each mode (public, dual, single), run both commands below with
2048 60 22050, 256 1 22050 and 480 1 48000 (block, minutes, input Hz).

```sh
python benchmarks/omnia_stream.py public 2048 60 22050
node benchmarks/wasm.mjs sonivestigia omnia_stream public 2048 60 22050
```

## Exploratory review of 25 recordings

**0.2.0 scope decision.** The technical review is complete. The project
maintainer approved deferring the [two-listener study](omnia.md#listener-agreement-in-future-research).
No listener agreement was measured. Omnia describes changes in the
supplied mixture. Applications decide which changes matter. Claims about
attack detection accuracy for this release are limited to the synthetic
conditions actually evaluated. The later [independent synthetic evaluation](omnia-independent-result.md)
passed the specified synthetic gates; these recordings remain exploratory.

### Coverage and change of material

The original plan named rain, friction, breath and claps. For this
exploratory review, **water droplets and flowing water** replace rain.
Three shower takes used a floor, a water surface and a wall, providing
continuous water sounds with varying impact and flow. The earlier water
recording provides another example. These clips support observations
about sustained sound and spectral variation. They do not establish
behavior in natural rain or isolate the acoustic effect of surface type.

| Group | Primary examples | Additional context | Clips |
| --- | --- | --- | ---: |
| First set | Water and clapping | Occupied room, tongue, utensils, paper handling, voice and a water/clap/voice mixture | 8 |
| Second set | Three shower, three friction, four breath and two clap takes | Barefoot walking | 13 |
| Startup comparison | Vowel already underway or delayed, on each of two devices | One take per device and condition | 4 |

Counting each file once gives four water, three friction, four breath
and three clap examples. The remaining eleven include the mixture and
the startup comparison. The three friction examples are cloth on cloth,
hands rubbing and paper on a desk. The earlier paper handling clip is
supplementary. The 25 decoded arrays were distinct. Repeated speakers,
devices and environments limit generalization. Distinct files do not
establish independent sources or sessions.

### Candidate replay

Used the [installed native candidate](release-0.2.0.md#native-evaluation-candidate)
and FFmpeg 9.1 to decode each original M4A directly to 48 kHz mono
float32 PCM. No additional gain, trimming or priming correction was
applied to these totals. Compared batch analysis with a fresh stream
per recording, pushing 4,096 samples per block and calling finish.
Alternate decodes and cropped controls below are excluded from the totals.

| Group | Seconds | Frames | Selected attacks |
| --- | ---: | ---: | ---: |
| First set | 118.699 | 10,228 | 306 |
| Second set | 204.032 | 17,578 | 796 |
| Startup comparison | 30.869 | 2,660 | 63 |
| Total | 353.600 | 30,466 | 1,165 |

All nine outputs and both time arrays matched exactly on all 25 files,
including NaN positions. This establishes agreement between processing
paths on these inputs. The 1,165 detections have no human reference
labels and cannot serve as a count of perceived events or false alarms.

### Interpretation

- **Relative rises.** A single-clap take contained 14 detections. The
  level at the prominent clap was 0.210. Each other detection had level
  below 0.00086. Quiet changes can qualify. An occupied room can contain
  multiple sources even when nobody is deliberately making a sound.
- **Breathing and friction.** Across the four breathing takes the median
  share of power below 125 Hz at attack frames ranged from 85% to 88%.
  The three rubbing takes yielded 68–73 detections each. Neither measure
  identifies the source of a rise or counts breaths or hand movements.
- **Continuous sound.** From 6 to 12 seconds the floor, water-surface
  and wall shower takes had 4, 0 and 0 attacks. Their median spectral
  centroids were about 5,855, 5,048 and 3,286 Hz. Sustained passages
  can differ substantially even when attack counts coincide.
- **Nearby peaks.** In one clap sequence the selected rise at frame 414
  had score 5.75. The stronger peak at 417 scored 32.10 and fell within
  the four-hop suppression interval. A timestamp can favor the first
  qualifying rise over the strongest one.
- **Startup.** The [first 21 clips](#first-attacks-in-21-exploratory-recordings)
  exposed sensitivity to decoding and available history. The [four vowel
  takes](#pcm-contract-check-and-disposition) confirmed the attack rules
  on the decoded inputs. Keep the original time origin and early frames.

All recordings, alternate decodes and derivatives remain exploratory.
Keep media and individual traces private, outside Git, packages, tuning
and independent evaluation. No detector threshold or release gate changed.

## First attacks in 21 exploratory recordings

**The first eight clips changed with AAC decoding. In the next thirteen,
the decoded signal already rose near the start and the short score history
favored the earliest peak.** No device model can be identified as the cause.
Keep the detector unchanged and retain startup detections in evaluation.

The [installed 0.2.0 candidate](release-0.2.0.md#native-evaluation-candidate)
at 43b20e1 has the same src tree as the Sonus Pictus reference af952fc.
This follow-up used only the two exploratory batches. No independent
inputs or listener labels were used. Only aggregate observations are
reported here. No media, identifiers or per-recording traces are included.

### Decode the same packets in different ways

All clips were 48 kHz AAC in M4A. Compare FFmpeg 9.1 decoding directly
to mono float32 with Apple afconvert decoding to native-channel float32
CAF followed by FFmpeg mono conversion. Also copy the AAC packets to
ADTS without re-encoding, decode with FFmpeg, and compare PCM sample
arrays. Use the same detector from the beginning of each resulting array.
Frame numbers are zero-based relative to each decoded start. Changing
the start also changes the time origin.

| Observation | Earlier 8 | Later 13 |
| --- | --- | --- |
| Recording device reported by the person who made the recordings | Mac (model unspecified) | iPhone 17 |
| Channels and ffprobe stream start | Mono, 0 ms | Stereo, 44 ms |
| Metadata | Voice Memos iPad encoder string, no iTunSMPB | iTunSMPB present, no encoder string reported |
| afinfo priming | 2,112 samples | 2,112 samples |
| Direct FFmpeg length relative to afinfo valid frames | +2,112 samples | Exact |
| Initial exact zeros after direct FFmpeg decoding | 1,024 in all eight | None |
| First attack, direct FFmpeg | Frame 4 in all eight | Frame 1 in all thirteen |
| First attack, Apple decode | Frame 1 × 1, 15 × 4, 16 × 3 | Frame 1 × 13 |
| First attack, ADTS decode | Frame 4 × 8 | Frame 4 × 1, 6 × 11, 7 × 1 |
| ADTS decode with first 2,112 samples removed | Frame 1 × 1, 15 × 4, 16 × 3 | Frame 1 × 13 |

The recorder confirmed the devices used for each batch. The word
“iPad” appears in the Mac files’ encoder metadata and does not establish
which hardware captured the audio. The two devices recorded different
performances, so device and recording conditions vary together.

For all eight earlier clips, direct FFmpeg output equaled the complete
ADTS decode sample for sample. For all thirteen later clips it equaled
the ADTS decode starting at sample 2,112 for the valid duration. Apple
decoding produced the valid length and a nonzero first sample in all
21 cases. Matching first-frame distributions do not establish equality
of Apple and FFmpeg sample values.

The 1,024 exact zeros (21.33 ms) cover only part of the reported
2,112-sample lead-in (44 ms). Frame 4 is centered at 46.44 ms. The
[Apple AAC timing example](https://developer.apple.com/documentation/quicktime-file-format/the_timing_and_synchronization_problem)
explains why a decoder may need to account for priming. The 2,112-sample
cut here is a diagnostic tied to these files. Applying it again to
already compensated PCM would remove valid input. Container timing,
export path and channel count differ together. These observations cannot
attribute the effect to a microphone, iPhone 17, Mac or app version.

### Separate window padding from score history

Resample the direct FFmpeg input once with Core. Feeding the resulting
22,050 Hz array back to Omnia reproduced the first attack in all clips.
For a separate calculation, center 512-sample windows every 256 samples,
weight squared samples by the normalized squared periodic Hann window
and difference consecutive power levels in dB with a 1e−12 power floor.
Set the initial rise to zero and keep only positive changes. The baseline
replay matched the first 12 public rises and scores on all 21 clips
(NumPy allclose with atol 1e−9 and default rtol). Apply the same strict
score threshold above 5 and local peak rule. Suppression cannot affect
the first accepted peak.

Hold the resampled PCM and frame grid fixed. Change only the left 256
missing samples of the short window, or only the history preceding rise
zero. For the latter, prepend 43 zero rises or borrow rises from frames
43–85 of the same clip, retaining the last 43 past values at each step.
The borrowed history is an offline sensitivity probe using future data.
It is unsuitable for a causal implementation.

| Short window / initial history | Earlier 8 first hits | Later 13 first hits |
| --- | --- | --- |
| Zero padding / available past only (current) | 4 × 8 | 1 × 13 |
| Reflection excluding the endpoint / available past only | 4 × 8 | 1 × 13 |
| Zero padding / 43 zeros | 4 × 8 | 1 × 1, 2 × 8, 3 × 4 |
| Zero padding / 43 borrowed rises | 4 × 8 | 1 × 1, 2 × 8, 3 × 4 |
| Reflection / 43 zeros | 4 × 8 | 1 × 1, 2 × 8, 3 × 4 |

In the later batch, reflection reduced frame 1 scores from 10.15–24.77
to 7.14–21.76. All still qualified. Padding contributes to the rise
but cannot alone explain those peaks. Frame 4 in the earlier batch has
a full short window and its score was unchanged by reflection.

The first rise is zero. At frame 1 the past is just [0], so the score
equals the positive rise in dB on active input. At frame 2 the past is
[0, r1]. Both its median and median absolute deviation equal r1/2.
For example, in one later clip a 10.62 dB rise scored 10.62, while
the next 28.0 dB rise scored about 4.3. This makes frame 1 a local
peak. With a zero-filled history the second rise wins that comparison.
The actual detector then suppresses four hops after the accepted peak.
Changing the history would change which onset represents a cluster.

### Startup controls

- Add 1,024 zero samples at 48 kHz before direct FFmpeg PCM. First hits
  move to frames 5–6 in the earlier batch and 2–4 in the later batch.
  Starting instead 0.5 s into each original clip leaves zero of eight at
  frame 4 and two of thirteen at frame 1. These edits change waveform,
  frame alignment and history together.
- Simulate starting mid-sound with a one-second constant 0.1 signal and
  0.1-amplitude 220 and 440 Hz cosines at 16 equally spaced phases each,
  at both 22,050 and 48,000 Hz. None of 66 inputs triggered at frame 1.
  Frame 1 scores ranged from 2.64 to 3.38. Other frequencies and live
  speech may behave differently.

No fixed frame should be discarded. An application that needs source
onset timing should retain the decoded time origin and flag early peaks
for interpretation. This study does not establish false-positive rates.

## Sustained vowel at recorder startup

**The Mac recording contains a short, decaying signal in the first
84 ms. We could not establish that it carries the sustained vowel's
pitch and harmonic series.** On the iPhone 17, the same test detected
a clear vowel pattern within that interval. This comparison uses four
additional exploratory takes, one per device and condition. The speaker
either sustained a vowel before pressing record or waited approximately
two seconds before starting. The latter is a control for sound present
without the intended vowel at startup. No independent data were used.

### Time origin and reference

Use the installed 43b20e1 wheel and the two decoding paths above. All
times below start at the first retained 48 kHz mono sample. For these
two Mac files only, discard the 2,112 priming samples retained by
FFmpeg. Keep the direct iPhone output and the Apple-decoded output on
both devices intact. The measurements below agreed at the displayed
precision across both paths. This compares decoders of the same AAC
files and cannot rule out effects introduced during recording or encoding.

Use Mono to estimate each take's median F0 over a later 300 ms voiced
interval beginning at 0.300 s for sustained takes and 2.700 s for
delayed takes. Compare the initial 4,032 samples with the first 4,032
samples of that reference interval. The later pitch differs across takes,
so each recording supplies its own reference. No Omnia attack decision
enters the pitch comparison.

| Device and condition | Later F0 (Hz) | Initial RMS relative to reference (dB) | Harmonic share, initial → reference | Period correlation, initial → reference |
| --- | ---: | ---: | ---: | ---: |
| Mac, already voicing | 218.4 | −42.1 | 1.3% → 93.8% | −0.029 → 0.938 |
| Mac, delayed voice | 209.3 | −38.3 | 10.3% → 91.4% | −0.148 → 0.934 |
| iPhone 17, already voicing | 206.3 | −7.7 | 84.5% → 95.9% | 0.859 → 0.943 |
| iPhone 17, delayed voice | 202.2 | −46.7 | 3.5% → 94.2% | −0.241 → 0.929 |

- Compute RMS on the original samples. For spectral analysis subtract
  the interval mean, apply a symmetric Hann window and calculate squared
  magnitudes of a 48,000-point real FFT. Sum bins within ±15 Hz of each
  of the first eight multiples of F0, including F0, rounding each center
  to the nearest Hz. Divide by the sum over all nonnegative bins. This
  descriptive share includes incidental energy. It is neither a fraction
  of speech nor a probability. Zero padding samples the spectrum at 1 Hz
  but the native spacing for 84 ms is about 11.9 Hz.
- For the mean-centered, untapered samples z and lag L rounded from
  48,000 / F0, compute dot(z[L:], z[:-L]) / dot(z, z). Decay or pitch
  drift can lower this value. Negative values do not imply silence.

### Is a short fragment hidden by averaging?

On Mac, 88.7% of the initial interval's energy fell in its first 20 ms
during the sustained take and 99.4% in the delayed control. Both then
had exact zeros starting at 84 ms, lasting to 126.7 and 148 ms
respectively. Thus a transient followed by a gap also occurred with
no intended vowel. The two transients need not have the same source.

The Mac sustained take's strongest initial spectral peak was near 45 Hz.
Its later 84 ms reference had peaks near 219, 437, 657 and 875 Hz.
Inspecting 0–24, 24–48 and 48–84 ms separately found an early component
near 874 Hz, but no persistent sequence at those multiples. Short windows
have limited frequency resolution. A weak or brief vocal contribution
remains possible. In contrast, the iPhone sustained take had peaks near
206, 415, 620 and 828 Hz across the full initial window. The series was
clear in the 48–84 ms portion. This does not establish voice at sample zero.

Two sensitivity checks support the comparison:

- Allow an alternative F0 anywhere from 170 to 260 Hz in 1 Hz steps.
  The maximum initial harmonic share was 2.35% on Mac and 86.36% on
  iPhone for the sustained takes. The delayed controls reached 15.41%
  and 9.69% respectively. Searching many pitches can raise chance overlap.
- Move the Mac sustained window to 170–254 ms while keeping the same
  later F0. The harmonic share rose to 85.3% and period correlation to
  0.924. The same measurement can recover the vowel soon after the gap.

### PCM contract check and disposition

**Closed for 0.2.0.** No attack detector discrepancy was found on the
tested PCM. The gap and the subsequent rise were present before Omnia
analysis. The recording or decoding stage responsible remains unknown.
Identifying it is outside the release scope.

We checked six PCM inputs from the four takes. These were the direct
FFmpeg decodes plus a second view of each Mac recording with the 2,112
priming samples removed. The two extra views are paired controls.
Using the same Core resampler, a separate calculation recomputed power
from squared samples weighted by the squared periodic Hann window,
then applied the documented rise, history, peak and suppression rules
over each complete clip, including the padded edges.

- All 3,924 frame rises and scores agreed with the installed candidate
  within absolute tolerance 1e−9. All 93 selected indices matched exactly
  and their timestamps agreed within 1e−12 seconds.
- Streaming in 4,096-sample blocks through finish reproduced batch rises,
  scores, attack indices and times exactly for every input.

This verifies the attack calculation given the resampled PCM. It does
not measure accuracy against human onset labels. Retain early frames
and document the [input timing caveat](omnia-api.md#interpret-attacks).
No detector change or further device investigation is required.
