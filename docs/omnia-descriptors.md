# Omnia research design — describing change in a mixture

[← Research plan](omnia.md) · [0.2.0 scope proposal](omnia-scope.md) · [Current API](omnia-api.md)

**Status.** Research hypotheses for later evaluation. Symbols, windows,
floors and thresholds below specify reproducible starting points. They
are not public fields, fitted parameters or new release criteria. Keep
the current attack rule and its output unchanged in every comparison.

## What can one channel tell us?

Describe a signal at a stated scale, in stated units, with the conditions
under which a value is undefined. A repeating hum, a new transient and
a slow fade can all matter simultaneously. An installation might map
the hum to color, a monitoring tool might track its disappearance and a
reviewer might choose to focus on a different component. Even two users
of the same physiological recording might focus on different sounds.
Those choices do not change a measurement. These proposals make no
claims about source identity, perception, diagnosis or clinical validity.

Given x = a + b, identical x can also arise from (a + u) + (b − u).
Even power contains a cross term. A fall can reflect cancellation,
a gain adjustment or fewer active components. Describe what changed
in x. Source separation would estimate component signals. Denoising
would choose a desired signal and modify the mixture. Neither follows
from a similarity score. Do not assign a usefulness label, alter PCM,
suppress an attack or gate one public measurement on another candidate.

The [periodic-background experiment](omnia-periodic.md) illustrates why.
A periodicity veto retained only 2 of 56 scheduled gain doublings within
the timing tolerance. Comparing repeated waveforms retained 45, yet
still lost some weak second sounds. All 56 complete stops showed a
level decrease. Only six had a nearby baseline attack. These synthetic
observations motivate separate measurements. They do not establish
how often any phenomenon occurs in a room.

## Shared conventions

Let x be finite mono PCM after Core resampling, F = 22,050 Hz, H = 256
samples and c = iH the center of frame i. A sample interval excludes
its right endpoint. Use float64 references, power floor ε = 10⁻¹² in
squared full-scale units and seconds on the existing clock. For even N,
use the periodic Hann w and define

```text
E_N(i) = Σ_j w[j]² x[c − N/2 + j]² / Σ_j w[j]²,  j = 0…N−1
L_N(i) = 10 log10(max(E_N(i), ε))
```

E_1024 equals level squared. The fixed reference is digital full scale.
It does not calibrate sound pressure or perceived loudness. Separate
time of measurement from time of delivery. Existing centered frames
use zero padding. For new research, mark padded support, insufficient
history and floor-limited values separately. Exclude padding from decisions
about starts and stops. An unavailable comparison yields NaN with a
reason in experimental logs. Never treat missing history as zero evidence.

## 1. Periodicity — does the waveform sustain a repeating cycle?

Measure local waveform agreement across several cycles. Use the 8,192
real samples ending just before c. For each integer lag k from 16 to 2,048,
take the last 6,144 samples and the same interval shifted back by k.
Subtract each segment's own mean to obtain u and v. Define

```text
P_i(k) = 2〈u,v〉 / (‖u‖² + ‖v‖²)
P_i = max_k P_i(k)
```

Require both centered mean squares above ε. Retain the signed curve
(−1 to 1), its peak and the maximizing lag in samples for research.
Break exact ties at the shortest lag. If no lag qualifies return undefined.
The lag range is an experimental search scale. The peak lag can be
a multiple of a period. It is not a fundamental frequency estimate.
The fixed comparison length avoids favoring short overlaps. A 10 Hz
period already exceeds this example's maximum lag. Repeat with doubled
lag and support to characterize the boundary.

**Test.** Use known integer periods, detuned tones, amplitude modulation,
chirps, missing fundamentals, two incommensurate components, colored
noise and DC. Compare the curve with a direct sum. Report lag error
separately for the generating period and its multiples, peak stability
over phase, ambiguity between competing peaks and the distribution
of maxima on nonperiodic signals. Smooth signals can have large
short-lag correlation. Compare maxima with interior local peaks and
a lag-matched shuffled control before interpreting periodic structure.
Do not optimize against Mono voicing labels.

**Value.** The current power descriptors discard phase. Flatness measures
spectral concentration. A narrow moving tone and a stable oscillator
can both have low flatness. Neither flatness nor Mono pitch confidence
reconstructs this lag curve for a mixture.

## 2. Recurrence — has a similar pattern appeared before?

Test the return of an ordered trajectory, including irregular repetition.
Use the eight band shares b at each frame. For M = 16 frames and
lags l = 16…172 hops, define the mean overlap of the two sequences

```text
R_i(l) = (1/M) Σ_{j=0…M−1} Σ_b sqrt(b[i−j,b] b[i−l−j,b])
```

R is dimensionless in [0,1]. Compare only fully observed sequences
with active frames throughout. Report invalid coverage, especially for
patterns containing pauses. For comparable maxima require the full
lag history and retain the number of valid lags. Log the peak and lag
with the shortest exact tie. Adjacent sequences can share underlying
PCM through analysis windows. Repeat with a minimum lag of M + 3
to remove that overlap. A constant spectrum can match everywhere.
Report the median across valid lags and peak minus median alongside
the maximum. A high flat profile alone provides no distinctive return.

**Test.** Repeat noise bursts with the same evolving filter shape but
different waveform phases, insert irregular gaps, reverse the trajectory,
shuffle frame order and vary playback speed. Include a static spectrum
and an isolated nonrepeating pattern. Measure retrieval of planted
return lags within one hop, rank of the known lag, peak contrast,
coverage and false matches against shuffled sequences. Treat exact
ties as ambiguous in retrieval statistics. Vary M and the lookback
independently. Test a pause-aware alternative separately.

**Value.** This is derivable from band_share and history. Existing change
compares adjacent normalized FFT bins and loses the ordered history.
Start with a downstream recipe. A library implementation would earn
its place through reproducible bounded buffering, consistent missing-data
handling or a measured speed advantage. Gain-insensitive recurrence
cannot express recurrence of absolute level on its own.

## 3. Prediction error — how well did a specified past model predict the next block?

Use a causal waveform prediction with an explicit horizon. Freeze the
lag k selected in section 1 using only samples before c. Predict the
H target samples y = x[c:c+H] by periodically extending the last k
samples. For j = 0…H−1,

```text
ŷ[j] = x[c − k + (j mod k)]
A_i = sqrt(Σ_j (y[j] − ŷ[j])² / H)
Q_i = Σ_j (y[j] − ŷ[j])² / (Σ_j y[j]² + Σ_j ŷ[j]²)
```

A has linear amplitude units. Q is dimensionless in [0,2]. Mark Q
undefined when combined mean power is at or below ε. If lag selection is
unavailable, mark both unavailable and tabulate coverage. Never use
target samples for fitting, normalization of the predictor or lag choice.
Only the error calculation sees the target. Timestamp the target start c.
Compare with a zero predictor and last-sample persistence on the same
eligible frames. Neither baseline requires a periodicity decision.

**Test.** Expect zero error on a correctly predicted exactly repeated
cycle. Verify Q = 1 for a nonzero prediction followed by zero, and Q = 2
for equal-energy sign inversion of the prediction. Introduce phase jumps,
slow drift, new transients and stationary random input. Hold the past
fixed and replace the future to verify identical predictions. Report
absolute and relative errors, error reduction versus both baselines,
coverage, false excursions per minute at fixed development thresholds
and response delay by change type. Random input can remain unpredictable
without a new event. A different predictor changes the quantity.

**Value.** This uses waveform information unavailable in the current API.
If error were evaluated on the same two segments used to select the lag,
normalized squared error would simply be 1 − P. The future target makes
this question distinct. Test whether the added cost buys information
beyond change, rise_db and periodicity on separate development fixtures.

## 4. Signed level change — how fast is measured power rising or falling?

```text
D_N(i) = L_N(i) − L_N(i−1)                  dB per hop
D_N(i) × F/H                                dB per second
positive part = max(D_N, 0), fall magnitude = max(−D_N, 0)
```

Use NaN for a missing predecessor in research. Record when either
endpoint touches the floor. A clipped difference across digital silence
depends on ε. Existing rise_db starts at zero and equals the positive
part for N = 512 on subsequent frames. Negative differences cannot be
recovered from rise_db. For N = 1024, the signed value is directly
available from level. The two time scales need separate names and tests.

A downstream reference for a complete batch is

```python
import numpy as np

def level_delta_db(level):
    db = 10 * np.log10(np.maximum(np.square(level), 1e-12))
    return np.diff(db, prepend=np.nan)
```

For incremental use carry the preceding dB value across callbacks. Do
not introduce a new first frame at each block. A single signed output
would suffice if a future short-window result is justified.

**Test.** Check linear ramps in dB on stationary carriers, gain steps,
time-reversed fades, fixed-amplitude low tones at varying phases, beating,
cancellation, clipping and floor crossings. For slopes compare interior
frames with the known slope. For steps compare the accumulated signed
change between plateaus with 20 log10 of the amplitude ratio. Report
bias, median and p95 absolute errors, wrong-sign fraction outside a
declared deadband, and excursions on constant-envelope controls.
Do not equate a one-hop finite difference with an instantaneous envelope
derivative. [Low-frequency controls](omnia-low-frequency.md) show how
window placement can move power even at fixed amplitude.

## 5. Offset — what ended, at which time scale?

Keep two operational targets separate. Use the following initial rules
to generate testable hypotheses, without claiming unique boundaries.

1. **Sustained fall.** For each candidate boundary i compare mean
   E_1024 over the 8 frames immediately before i and the 8 starting at i.
   Log the signed dB ratio of floored means. With active prehistory,
   mark the first crossing to ≤ −6 dB. Rearm when the ratio rises above
   −3 dB. Timestamp the first crossing, with no implied source label.
   Compare the same rule on each band power. A fall can leave a loud
   mixture and need not terminate an event.
2. **Entry into a low-level state.** After observing power above 2T,
   timestamp the first of 8 consecutive E_1024 values ≤ T. Confirm after
   the eighth and rearm above 2T. Sweep T = 10⁻⁸, 10⁻⁶, 10⁻⁴ in digital
   power on development data. The state depends on the chosen threshold. A clip starting below T has no
   observed transition. If capture ends before confirmation, mark it
   censored. Never create a stop from finish padding.

**Test.** Generate complete stops, fades of known duration, pauses shorter
and longer than the dwell time, an added periodic component stopping over
another, equal-power source replacement, cancellation and gain reduction
with the source still running. Include identical truncated signals with
different amounts of true trailing silence. Annotate the physical change,
the known threshold crossing and the last nonzero source sample separately.
A fade can have very different times for all three. Report signed timing
bias relative to each applicable target, precision and recall with one-to-one
matching at ±25, ±50 and ±100 ms, duplicates, misses, false offsets per
minute, unconfirmed tails and confirmation latency. Report unobservable
source changes separately. Never score a nearby attack as an offset.

**Value.** These rules use current outputs and state. A public event would
also commit to hysteresis, dwell, time convention, boundaries and reset
behavior. Compare simple downstream rules before freezing any event API.
An isolated component can end with no measurable drop in mixture power.

## How to distinguish a change in the signal from a measurement effect

For each test preserve the generated components, the exact mixture,
the sampling and gain operations, and an analytic envelope or scheduled
change where defined. The analyzer receives only the mixture. Use two
references, one for the stipulated measurement on that PCM and another
for the physical or synthesized event. Agreement with the first can
coexist with a mismatch to the second.

| Intervention | Hold fixed | Evidence to report |
| --- | --- | --- |
| Shift by 0–255 samples and restore the time origin | Continuous envelope and source schedule | Error versus hop offset and carrier phase |
| Vary window, hop and lag search range one at a time | Identical PCM | Smearing, alias peaks, effective delay and range-edge maxima |
| Change block boundaries and flush points | Entire input including its end | First divergence by frame, mask and pending decision |
| Vary input rate, resampling, channel sum and gain | Known generated sources | Changes caused by the acquisition chain, floor or cancellation |
| Swap sources at matched power or change only phase | Energy or band profile | Which measurements can distinguish the change and which cannot |
| Add a second source or repeat a pattern irregularly | Original component and exact timing | Paired changes, lost and gained matches, incidental matches with the addition absent |

An implementation discrepancy requires disagreement with the defined
measurement beyond numerical tolerance. Dependence on window phase
under the correct calculation is a scale limitation. A reference event
that leaves the mixture unchanged is unidentifiable from this input.
For recordings without isolated components, report observations and
uncertainty. Do not assign a cause from timing agreement alone.

## Streaming feasibility

Analytic estimates below are for the candidate algorithms. They are
not runtime measurements. H/F = 11.61 ms. Report history needed at
startup separately from lookahead. A joint callback currently waits
512 samples (23.22 ms) after c. A past-only result can share that deadline.

| Candidate | Earliest complete evidence relative to c | Persistent state and direct work per hop |
| --- | --- | --- |
| Periodicity | At c, after 8,192 real history samples (371.52 ms) | 32 KiB float32 PCM ring. 2,033 lags × 6,144 pairs ≈ 12.49 million products plus normalization. Benchmark FFT cross-correlation with prefix sums against the direct oracle. |
| Recurrence | Current long frame, +23.22 ms. Full 188-frame history requires about 2.2 s | 188 × 8 float64 shares = 11.75 KiB plus validity. 157 × 16 × 8 = 20,096 terms. Test rolling sums without growing a full similarity matrix. |
| Prediction error | Target received at +11.61 ms after history warmup | Reuse the past lag fit. 256 comparisons plus reductions, ≤1 KiB float32 target. Charge lag search if requested alone. |
| Signed change | +11.61 ms short or +23.22 ms long | One previous value per scale. Constant work if power exists. Otherwise include windowed power computation. |
| Fall or low state | +104.49 ms from first candidate center (512 + 7 × 256 samples) | Two 8-frame sums or a dwell counter and hysteresis state. 128 bytes for a 16-value float64 ring per channel of evidence. |

State sizes exclude allocator overhead, temporary FFT buffers, callback
storage and resampling. A centered first complete frame also needs real
left context. Do not backfill invalid startup values with zeros. If a
future offset decision needs confirmation, test a separate delayed delivery
path so the dense frames and current attacks keep their original deadline.

### Benchmark plan and publication criteria

1. Build pure NumPy direct references. Check zero, constants, short clips,
   floor crossings, tied maxima and end truncation. Verify units and support
   analytically before tuning. Record generator, seeds, hashes and runtime.
2. Use development inputs only. Compare isolated candidates, combined
   requests and downstream recipes on the same data. Change one factor at
   a time. Include irregular environmental rhythms, mixtures, repeated
   machine cycles and brief transients. Keep all variants of one base
   recording together. Report per-family metrics and paired uncertainty
   by independent clip, never counting overlapping frames as independent.
3. Compare batch and stream at 22,050, 44,100 and 48,000 Hz, single samples,
   255/256/257, 4,096, random splits and exact transition boundaries.
   Require the same indices, masks and event lists within a runtime.
   Start with relative 1e−5 and absolute 1e−7 for finite values. Inspect
   disagreements near floors and ties individually across native Python
   and Pyodide. Verify current output values, ordering and latency with
   every candidate disabled and enabled.
4. Replay 1, 10 and 60 minutes with discarding callbacks after warmup.
   Measure incremental wall time versus the same existing outputs,
   real-time factor, p95/p99 push cost, timestamp-to-delivery delay,
   retained state bounds, peak RSS and WebAssembly heap. Repeat on named
   hardware. Separate device buffering, resampling and processing.
5. Before proposing a public field, demonstrate an interpretable increment
   over the closest existing recipe on multiple signal families, stable
   definitions under the controls above, bounded optional cost and useful
   behavior when requested alone. Predeclare acceptance criteria before
   fresh evaluation. Keep the current release's independent data sealed.
   A useful research measurement can remain an example or benchmark.

### Methodological context

Lag-based waveform comparisons are informed by
[de Cheveigné and Kawahara, 2002](https://doi.org/10.1121/1.1458024).
Time-separated feature comparisons draw on
[Foote, 1999](https://doi.org/10.1145/319463.319472).
The proposed formulas, scales and tests above are local research choices.
