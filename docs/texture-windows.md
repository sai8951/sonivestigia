# Texture window experiment · 0.2.0 development

[← Research plan](texture.md#window-length-comparison) · [README](../README.md#documentation)

**Keep 1,024 samples for the spectral reference. Evaluate a separate
512-sample attack path next.** The reference met the pooled 12 ms timing
target, but often anticipated isolated attacks. Shortening the window
reduced that bias while blurring the 125 Hz boundary. These are synthetic
development measurements. No held-out seeds, human recordings or listening
ratings were used. No release settings have been frozen.

## Attack timing

The 1,024-sample development grid selected level rise at threshold 5.
Hold this choice fixed across rows. Bias is median detection minus onset.
Absolute errors include matched attacks only. FA/min uses 40 minutes of
negative controls per window.

| Samples | Precision | Recall | F1 | Bias ms | Median absolute ms | p95 absolute ms | FA/min |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 256 | .9981 | .9622 | .9798 | +2.24 | 3.54 | 10.29 | .15 |
| 512 | .9994 | .9998 | .9996 | −1.00 | 3.76 | 9.85 | .05 |
| 1024 | 1.0000 | .9919 | .9959 | −8.74 | 8.75 | 19.59 | 0 |
| 2048 | .4604 | .3793 | .4160 | −18.79 | 18.79 | 24.28 | 0 |

For the 9,639 attacks matched at both 512 and 1,024, the median absolute
errors were 3.74 and 8.75 ms respectively. The improvement survives
pairing. At 2,048 only 3,687 attacks matched both windows. A peak outside
±25 ms counts as both a miss and a false detection if unmatched. The
apparently bounded p95 therefore hides severe early triggering.

| Samples | Impulse recall | Burst recall | Decay recall | Impulse median absolute ms |
| ---: | ---: | ---: | ---: | ---: |
| 256 | .8883 | .9985 | 1 | 2.54 |
| 512 | 1 | .9994 | 1 | 3.45 |
| 1024 | 1 | .9756 | 1 | 11.47 |
| 2048 | .3549 | .3333 | .4497 | 21.90 |

At 22,050 Hz the reference triggered a median 16.26 ms early on isolated
impulses in silence and 7.23 ms early at +10 dB. A centered Hann window
sees future energy. The first jump from the numerical floor can dominate
the dB rise long before the center reaches the impulse. A constant timestamp
correction would overcorrect some noisy attacks. At +10 dB, reference burst
recall fell to .9028 at 48 kHz. Inspect the noise floor before attributing
that difference to resampling because noise realizations also vary by rate.

At 1,024 and threshold 5, spectral change alone scored .4835 F1 and the
maximum of both cues scored .8394. Both produced 9 FA/min. The change
cue ignores inactive-to-active transitions and responds to spectral
variation in controls. Keep it as a descriptor. Lowering rise threshold to
3 gave full recall but 3 FA/min. Raising it to 8 reduced recall to .8550.
Even the best 2,048 grid entry under the false alarm budget reached only
.5457 F1 (rise, 3).

## Smoothing and closely spaced attacks

Median 10–90% power rise time in ms for a 1 kHz carrier, linear amplitude
.1 to .9, 32 onset phases spaced eight samples apart. Crossings are
linearly interpolated between frame powers. Even a step has a nonzero
measured width because of the window and frame grid.

| Ramp ms | Input power rise | 256 | 512 | 1024 | 2048 |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 0 | 9.69 | 16.10 | 20.09 | 36.80 |
| 5 | 3.47 | 10.14 | 16.35 | 20.39 | 36.90 |
| 20 | 13.86 | 19.02 | 19.76 | 25.30 | 38.83 |
| 50 | 34.65 | 36.89 | 37.44 | 39.96 | 49.49 |

Over all 256 hop offsets, the raw impulse rise peak at 1,024 occurred
10.79–22.36 ms early. At 2,048 the range was 33.47–45.03 ms early.
At 256, one offset was completely blind at the Hann endpoint. Near that
endpoint the attenuated impulse can also disappear into background noise.
Of 362 missed impulses at 256, 360 fell in offsets 96–159 relative to
the frame center grid, around the window boundary at offset 128.

For 32 impulse pairs per gap at 512, two peaks occurred inside the pair
interval extended by 25 ms at either end in 0 cases at 20 and 40 ms,
and all cases at 60, 80, 100 and 150 ms. This is a count probe only.
Four suppressed hops enforce at least 58.05 ms between reported peaks.

## Low-frequency behavior

Two-second tones at 25–200 Hz in 5 Hz steps, four quadrature phases.
Exclude five frames per edge. Width interpolates the 90% and 10% crossings
of median power share below 125 Hz. Sweeps traverse 40–100 Hz in four
seconds. Errors are median absolute centroid errors in Hz.

| Samples | Transition width Hz | Share at 100 Hz | 40 Hz signed error p5…p95 Hz | Up sweep | Down sweep |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 256 | 112.79 | .7421 | −4.02…50.47 | 9.035 | 10.217 |
| 512 | 56.50 | .6329 | −6.64…10.35 | .1202 | .1261 |
| 1024 | 28.69 | .9572 | −0.066…0.070 | .0030 | .0032 |
| 2048 | 15.13 | .9998 | −0.00092…0.00136 | .000091 | .000095 |

Median low-band share by tone frequency. Lines follow table order
(256, 512, 1,024 and 2,048 samples). The steepest transition is at 2,048.

```mermaid
xychart-beta
    x-axis "Tone (Hz)" [25, 50, 75, 100, 125, 150, 175, 200]
    y-axis "Power below 125 Hz (%)" 0 --> 100
    line [99.5, 96.9, 89.1, 74.2, 53.7, 32.2, 15.1, 5.0]
    line [99.9, 99.9, 93.4, 63.3, 21.9, 2.2, 0.0, 0.0]
    line [100.0, 100.0, 100.0, 95.7, 28.0, 0.0, 0.0, 0.0]
    line [100.0, 100.0, 100.0, 100.0, 41.7, 0.0, 0.0, 0.0]
```

Bin-center assignment shifts the effective boundary. At 512, the last
included bin is 86.13 Hz and the next is 129.20 Hz. Even a 100 Hz tone
loses over a third of its power to the next band. At 2,048, the upward
sweep changes low-band share by only −.000032 between the first and last
40 interior frames. Its centroid still follows the sweep. Use both measures.
Very small centroid errors on clean single tones do not imply that nearby
simultaneous tones are resolvable.

## Cost and latency

Apple M4 Pro, native Python 3.13.18 / NumPy 2.5.5 and Node Pyodide 0.28.3
(Python 3.13.2 / NumPy 2.2.5). Median of seven warm runs after one warmup,
10 seconds of fixed noise, all cue scores and rise peak picking. RSS in MiB
is the cumulative process high-water mark in row order, including runtime.
It cannot establish bounded streaming memory.

| Samples | Native ms | Pyodide ms | Native RSS | Node RSS | Peak lookahead ms |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 256 | 2.89 | 5.27 | 45.8 | 241.8 | 17.41 |
| 512 | 3.47 | 6.07 | 53.5 | 245.4 | 23.22 |
| 1024 | 5.60 | 8.70 | 97.6 | 252.2 | 34.83 |
| 2048 | 8.03 | 14.18 | 124.6 | 266.5 | 58.05 |
| 512 + 2048 | 12.04 | 20.09 | 124.6 | 267.7 | 46.44 aligned |

Single-window lookahead is half a window plus one hop. A 512 peak can
arrive after 23.22 ms. Waiting for the same centered 2,048 spectrum adds
23.22 ms. Dual cost includes both complete cue calculations and only the
short peak picker. These are batch costs and theoretical delays, excluding
resampling, buffering and callback scheduling. Only timing and memory were
benchmarked under Pyodide. Test a 512 + 1,024 combination next, including
streaming latency and cross-runtime correctness, before adding complexity.

## Reproduction

From the repository root with NumPy installed, run the first three commands.
The last requires Node and the existing sibling Vox Picta Pyodide runtime.

```sh
PYTHONPATH=src python benchmarks/windows.py
PYTHONPATH=src python benchmarks/windows.py probes
PYTHONPATH=src python benchmarks/windows.py runtime
node benchmarks/wasm.mjs sonivestigia windows runtime
```

The grid uses 20 development seeds × 3 rates × 3 families × 3 backgrounds
× 18 attacks = 9,720 references per window. Each 10 s clip contains one
family with at least 300 ms separation. Each attack is assigned its
nearest eligible detection if available and matching intervals cannot overlap. SNR uses
the first 50 ms before resampling. The four controls are a tone, a slow
gain ramp, white noise and a slowly varying two-tap noise filter. Rate
variants share scheduled times before sample rounding. Conditions and
variants reuse material, so the reference count is not an independent
sample size.

The first command prints precision, recall, F1, median signed error,
median absolute error and p95 absolute error in ms, or FA/min for controls.
It also emits per-rate and background rows and eight 32-sample phase bins
with total, misses and matched median absolute error. The second prints
5th, 50th and 95th percentiles for tone errors and shares plus the timing
and sweep probes. Native resampled PCM SHA-256 in generator order (little
endian float32) was
`3c4ba211c17d349a6b117bd090f06239264a054c232c2a0144ccb6cf01e048f7`.
