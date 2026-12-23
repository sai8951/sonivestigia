# Omnia attack detection on steady low frequencies

[← Research plan](omnia.md) · [Window study](omnia-windows.md) · [Streaming baseline](omnia-stream.md) · [README](../README.md#documentation)

## Question and scope

Can a detector reject the periodic power fluctuations of a sustained low
tone while preserving the first rise of a new sound? This is a development
experiment on synthetic PCM only, based on af952fc. No field recordings
or evaluation seeds 100–119 were used. All alternatives live in the
[benchmark](../benchmarks/omnia_low.py). The public API, defaults and
package source are unchanged.

The negative label means *no new amplitude onset in the scored interval*.
An Omnia attack currently means a relative rise in short-window power.
The two definitions diverge for a constant-amplitude sine. Its squared
waveform oscillates at twice the input frequency. The squared Hann weights
can sample a trough in one frame and a crest in the next. This produces a
real power rise even with no change in the amplitude envelope. The results
below describe that limitation. They cannot identify the origin of a
particular detection in a room recording.

## Eight detectors

All use 22,050 Hz, 256-sample hops, periodic Hann windows and the current
43-hop median/MAD scoring function. Keep the score threshold strictly
above 5, one future hop for peak confirmation and four suppressed hops
after acceptance. Additional tests are applied before suppression. A
rejected candidate does not block a later peak. No parameter sweep was
used to optimize the alternatives.

- **512** is the existing attack rule. Verify its indices against the public
  detector on every original development clip and mixed attack fixture.
- **256, 1024, 2048** replace only the power window length.
- **Mean3** averages the current and two preceding 512 powers before
  converting to dB. Missing history has zero power.
- **Guard** accepts a 512 peak only if the greater of current and next
  power exceeds the maximum of the previous nine powers by more than
  1 dB. Nine hops cover about 104 ms. The next power is already available.
- **Dual** requires the 512 peak and a rise above 1 dB in 1,024-sample
  power at the same center relative to the preceding center.
- **Triple** adds the same requirement on 2,048-sample power.

The last two combine evidence for one decision. Both keep the short peak's
timestamp. A long window only needs to show rising power, so its own peak
can fall elsewhere. The 1 dB margin is an exploratory choice. The normal
Omnia pipeline uses 1,024 samples for descriptors without an attack vote.

## Frequency, amplitude and phase

Generate 3 s tones with no fade. Score only [0.5, 2.5) s to exclude startup,
edge padding and initial history. Use 1–60 Hz in 1 Hz steps plus 21.5332,
43.0664, 80, 100 and 1,000 Hz. The two fractional probes are exactly one
quarter and one half of the frame rate. Test six peak amplitudes and eight
phases kπ/8, k = 0…7. The other half-cycle gives the same power. This
makes 3,120 clips. Each integer-grid frequency contributes 16 scored
seconds per amplitude. Each row below reports pooled **false detections
per minute** at peak amplitude 0.05. The full integer grid contributes
16 minutes per detector. The five extra probes are excluded from the rates.

| Detector | 1–4 Hz | 5–9 Hz | 10–19 Hz | 20–29 Hz | 30–60 Hz | 1–60 Hz |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 512 | 300 | 792.75 | 729 | 294 | 0 | 256.56 |
| 256 | 300 | 793.50 | 768.75 | 705 | 105.48 | 386.25 |
| 1024 | 300 | 605.25 | 48 | 0 | 0 | 78.44 |
| 2048 | 0 | 0 | 0 | 0 | 0 | 0 |
| Mean3 | 0 | 0 | 0 | 0 | 0 | 0 |
| Guard | 0 | 0 | 0 | 0 | 0 | 0 |
| Dual | 300 | 792.75 | 729 | 153.38 | 0 | 233.12 |
| Triple | 300 | 772.50 | 45.38 | 0 | 0 | 91.94 |

The frequency mix deliberately emphasizes very low tones. These high
rates should not be extrapolated to ordinary recordings. Zero indicates
no detections observed on the specified grid. This is not a continuous
frequency bound.

**Amplitude.** At 1e−6 all arms were silent because weighted power
remained at or below the 1e−12 floor. At 2e−6, 1e−5, .001, .05 and .5,
baseline rates were 103.25, 254.56, 256.56, 256.56 and 256.56 per minute.
The stable rates at ordinary levels are consistent with a ratio of powers.
A fixed level cutoff would also remove quiet genuine attacks.

**Phase.** At amplitude .05 the baseline produced 12–16 detections per
two seconds at 20 Hz and 19–21 at 25 Hz. There were none at the tested
integer frequencies from 27 through 60 Hz. At exactly 21.5332 Hz, counts
in phase order were 28, 0, 0, 0, 29, 0, 0, 0. A hop moves the sine by a
quarter cycle, so the power alternates between two phase-dependent values.
At 43.0664 Hz a hop spans half a cycle, giving identical power every hop.
One starting phase or a single frequency sweep could hide this effect.

## Known attacks

Reuse the [original development protocol](omnia-windows.md#reproduction)
with 9,720 isolated targets and 40 minutes of negative controls across
three rates. Seeds 0–19 only. Match the closest detection within ±25 ms
of the scheduled start. Target neighborhoods are disjoint. Count duplicates
as false positives. Timing measures matched attacks only. A negative bias
means early detection. The p95 is censored by the matching tolerance.

| Detector | Recall | F1 | Bias ms | Median absolute ms | p95 absolute ms | Control FA/min |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 512 | .9998 | .9996 | −1.00 | 3.76 | 9.85 | .05 |
| 256 | .9622 | .9798 | +2.22 | 3.54 | 10.29 | .15 |
| 1024 | .9919 | .9959 | −8.74 | 8.75 | 19.59 | 0 |
| 2048 | .3793 | .4160 | −18.79 | 18.79 | 24.28 | 0 |
| Mean3 | .9576 | .9710 | −.86 | 3.92 | 9.96 | 2.775 |
| Guard | .9998 | .9996 | −1.00 | 3.76 | 9.85 | .05 |
| Dual | .9998 | .9996 | −1.00 | 3.76 | 9.85 | .05 |
| Triple | .9573 | .9779 | −1.18 | 3.95 | 9.88 | .05 |

### Attacks on top of low tones

At 22,050 Hz use 10, 20, 25 and 40 Hz beds of amplitude .01, eight phase
and timing seeds, three attack families (impulse, noise burst with 5 ms
rise, decaying 65 Hz sine), two SNRs and 18 scheduled starts per 10 s clip.
This yields 3,456 targets. Set SNR by the first 50 ms of each attack and
the co-located bed. The final column removes the attacks and counts
incidental matches at the 576 distinct scheduled positions. A high count
means that timing matches alone overstate sensitivity. No subtraction
is justified because adding a sound changes the peak history.

| Detector | Precision | Recall 0 dB | Recall +10 dB | F1 pooled | Median absolute ms | Bed-only matches / 576 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 512 | .1474 | .4826 | .7552 | .2381 | 4.40 | 211 |
| 256 | .1139 | .5318 | .6869 | .1919 | 5.94 | 271 |
| 1024 | .4455 | .1343 | .9543 | .4900 | 4.54 | 56 |
| 2048 | .9314 | 0 | .2749 | .2395 | 19.77 | 0 |
| Mean3 | .9517 | .0509 | .9751 | .6667 | 3.76 | 0 |
| Guard | .9594 | .5880 | 1 | .8689 | 3.58 | 0 |
| Dual | .2171 | .5023 | .8426 | .3282 | 3.76 | 139 |
| Triple | .3808 | .3796 | .8171 | .4654 | 4.63 | 56 |

**Closely spaced sounds change the decision.** For 32 isolated impulse
pairs per gap, require a match for each member. Vary the start relative
to the hop grid. At 60, 80, 100, 120 and 150 ms, 512 and both fusion
rules matched 32/32 pairs at every gap, whether the second amplitude
was equal or one quarter of the first. Guard matched 10, 8, 10, 32, 32
equal pairs respectively. For the weaker second impulse it matched
0, 0, 0, 22, 32 pairs. The earlier peak dominates the nine-hop history.
The excellent isolated scores of Guard therefore do not transfer to rapid
sequences. These pairs are synthetic impulses, with no claim about the
number of perceived events in a mixture.

## Streaming latency and cost

Apple M4 Pro, native Python 3.13.18 / NumPy 2.5.5 and Node 24.24.0 /
Pyodide 0.28.3 / NumPy 2.2.5. Replay 10 seconds of the first mixed seed-7
fixture at 22,050 Hz. After one warmup take the median of five runs.
Measure the detector alone, including frame bookkeeping and timing probes.
The fusion prototypes calculate extra weighted powers directly. A future
joint path could reuse power from the 1,024 spectrum. The figures do not
include resampling, FFT descriptors, capture or browser scheduling.

Each time pair is native / Pyodide, in ms. The p95 is frame center to
simulated arrival of the releasing block plus measured push time, excluding
the final flush. The cost columns are elapsed time for the full 10 seconds.

| Detector | Lookahead ms | p95 at 256 | Cost at 256 | Cost at 2048 |
| --- | ---: | ---: | ---: | ---: |
| 512 | 23.22 | 23.26 / 23.30 | 30.07 / 64.15 | 4.97 / 9.81 |
| 256 | 17.41 | 23.26 / 23.30 | 29.69 / 61.66 | 4.92 / 9.53 |
| 1024 | 34.83 | 34.87 / 34.92 | 30.43 / 63.20 | 5.35 / 10.40 |
| 2048 | 58.05 | 58.09 / 58.14 | 30.83 / 65.63 | 5.93 / 11.29 |
| Mean3 | 23.22 | 23.26 / 23.31 | 31.28 / 65.42 | 5.26 / 10.26 |
| Guard | 23.22 | 23.27 / 23.32 | 35.70 / 75.31 | 5.62 / 11.57 |
| Dual | 23.22 | 23.27 / 23.33 | 39.61 / 82.23 | 6.82 / 13.53 |
| Triple | 46.44 | 46.51 / 46.57 | 49.53 / 101.60 | 9.17 / 17.73 |

A single detector needs half its window plus a hop. Dual fits both the
short peak's right neighbor and the current long power into 512 future
samples. Triple waits for 1,024 future samples. Blocks of 2,048 increase
baseline p95 to about 104.5 ms and Triple to 127.8 ms. Small differences
in compute time are subject to run variance. For each runtime, all arms
gave the same peak indices for whole versus 127, 256, 257 and 4,096 sample
pushes on one mixed clip and three truncations. Pending votes cross block
boundaries and suppression starts only after a decision.

## Decision

**Retain 512 as the default for now.** Keep the low-frequency case open.
The original control set substantially understates this failure mode.
Simply extending the window either moves the problem down in frequency
or sacrifices onset timing and recall. Mean3 rejects periodic fluctuations
on the grid but misses most 0 dB mixed attacks and exceeds the previous
one-false-alarm-per-minute budget on the original controls.

Dual preserves timing, isolated recall and close pairs. It cuts the
integer-grid rate by only 9.1%, almost entirely at 20–29 Hz. Both windows
can rise together on slower cycles. Triple cuts it by 64.2% but doubles
lookahead and loses sensitivity. These results apply to the tested
conjunction rule. They leave other ways of combining windows open.

Next, test whether a long-window estimate of sustained periodic modulation
can condition the short detector only while a stable bed is present. Include
a return-to-quiet control to protect weaker following sounds. Compare
against unchanged 512 on detuned tones, amplitude modulation, low-frequency
mixtures and closely spaced decays before considering an API or threshold
change. Reserve the independent set until decisions are frozen.

## Reproduce

From the checkout with NumPy installed. The Node harness uses the local
sibling Pyodide runtime described in the streaming study. Commands print
JSON lines. Stationary summaries follow the six frequency columns above.
Accuracy metrics are precision, recall, F1, bias, median absolute and p95
absolute error in ms, or FA/min for controls.

```sh
export PYTHONPATH=src
for task in stationary accuracy coincidence pairs check runtime
do
    python benchmarks/omnia_low.py "$task"
done
node benchmarks/wasm.mjs sonivestigia omnia_low check
node benchmarks/wasm.mjs sonivestigia omnia_low runtime
```
