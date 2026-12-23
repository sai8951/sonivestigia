# Omnia and sustained low-frequency patterns

[← Research plan](omnia.md) · [Previous low-frequency experiment](omnia-low-frequency.md) · [Benchmark](../benchmarks/omnia_periodic.py) · [README](../README.md#documentation)

**Keep the current 512-sample detector.** Checking whether a waveform
repeats reduced detections on some sustained backgrounds without extra
lookahead. It still removed some nearby weak attacks and some starts
of a second periodic source. Periodicity alone was especially unreliable
as a reason to discard a change.

Omnia describes mixtures. Any component, including an ongoing periodic
source, can be the subject of interest. Here a false detection means a
peak where the synthetic schedule contains no discrete onset. A swell,
beat or cycle can be meaningful in an application. This benchmark
definition does not assign sound sources to a noise category.

## Scope and comparison

Development experiment against dc7d356. All inputs are generated,
single-channel float32 PCM at 22,050 Hz. These are stress tests, with
no measured appliance characteristics. The previously discussed occupied
room is a living environment with appliances, people and a dog. It is
unsuitable as a known-silent control. No recordings, derived clips or
independent evaluation data were used. No library code was changed.

Use the same 512-sample power measurements, 256-sample hop, adaptive
score, threshold above 5 and four-hop suppression in all three arms.
Confirm peaks with one right neighbor. Apply any extra condition before
suppression. A rejected peak leaves the next four hops eligible, so a
rule that removes candidates can also uncover later attacks.

- **Baseline** reproduces the public attack indices. Each accuracy run
  asserts equality with Omnia on the same PCM.
- **Veto** rejects any candidate when prior low-frequency periodicity
  persists. This deliberately tests the cost of relying on periodicity alone.
- **Repeat** rejects a candidate only when the recent history is periodic
  and the current waveform closely matches an earlier cycle. A failed
  periodicity check always leaves the short detector in charge.

### Long history without extra lookahead

Use the 12,800 samples (580.5 ms) immediately before the left edge of
the current short window. Stay with the baseline until that history is
available. Average non-overlapping groups of 32 samples. Require at least
65% of the summed squared FFT magnitudes of this centered, Hann-windowed
sequence between 5 and 60 Hz. This coarse test uses block means rather
than a calibrated low-pass filter. Out-of-band components can alias.

Test lags from 24 to 112 block means (34.8–162.5 ms). For each of two
consecutive 144-block sections compare the section with its delayed copy
using twice their dot product divided by the sum of their squared norms.
Choose the lag maximizing the lower similarity. Require at least .85 in
both sections at that lag. The lag can span several cycles. It does not
estimate source pitch.

Repeat then checks 768 original samples covering the current and next
short windows. Reject if squared prediction error against the delayed
copy is at most 10% of the delayed energy. The comparison uses no gain
fitting, so an abrupt gain change can pass. This is a diagnostic rule.
The margins were chosen for exploration and have no perceptual calibration.
Only the benchmark peak list changes. No audio is subtracted or filtered.

## Synthetic backgrounds

Eight 8 s clips per family, RMS .003 over each full clip. Seeds 0–7
set phases and cycle twice through 10, 15, 20 and 25 Hz. Score [1, 7) s
on background-only clips to exclude startup and padding. Each family
contributes 48 s, with 384 s overall. Rates are detections per minute.

| Background | Construction | Baseline | Veto | Repeat |
| --- | --- | ---: | ---: | ---: |
| Sine | Single carrier | 611.25 | 0 | 0 |
| Harmonics | Add second and third at .35 and .18 amplitude | 320 | 0 | 0 |
| Multiple | Add 32.7 and 51 Hz at .65 and .4 | 610 | 13.75 | 541.25 |
| AM | Harmonic mixture, ±40% at .4 Hz | 318.75 | 0 | 0 |
| FM | Sine, ±.9 Hz at .3 Hz | 560 | 0 | 0 |
| Beats | Second sine 1.5 Hz higher at .85 amplitude | 555 | 303.75 | 456.25 |
| Mixed | Harmonic mixture plus Gaussian noise, SD .18 before scaling | 221.25 | 0 | 95 |
| Aperiodic control | White Gaussian noise | 0 | 0 | 0 |
| **Pooled** | Equal duration by family | **399.53** | **39.69** | **136.56** |

Repeat reduced the pooled rate by 65.8%. It worked beyond pure sinusoids
on these harmonic and slowly modulated examples. Its reduction was only
11.3% on multiple components and 17.8% on beats. A single historical lag
cannot reliably predict several evolving phases. Estimates from eight
deliberately low-frequency fixtures per family should not be extrapolated
to a room or appliance population.

## Known superimposed attacks

For each bed and seed, schedule ten starts at least .49 s apart. Test
an impulse, a noise burst with a 5 ms rise, and a decaying 65 Hz sine.
Use 50 ms signals. Scale RMS over the event to −6, 0 or +10 dB relative
to the full-clip background RMS. Local ratios vary with the bed. This
gives 5,760 targets. Match the closest detection within ±25 ms in disjoint
intervals. Precision counts every unmatched peak in the full clip. Report
absolute timing error only for matches, so p95 is censored at 25 ms.

| Detector | Recall −6 dB | 0 dB | +10 dB | Pooled recall | Precision | Median / p95 error ms |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Baseline | 38.18% | 60.52% | 86.51% | 61.74% | 10.87% | 3.58 / 22.22 |
| Veto | 3.54% | 12.24% | 17.66% | 11.15% | 6.62% | 3.27 / 21.75 |
| Repeat | 41.35% | 65.89% | 94.27% | 67.17% | 19.86% | 3.58 / 19.95 |

Repeat gained 385 matched positions and lost 72 relative to baseline.
Of the losses, 50 were in the weakest group. The absolute median stayed
similar on different matched subsets. Low precision reflects many background
peaks and the inclusion of startup. Even without inserted attacks, the
same 640 scheduled locations yielded 222 incidental matches for Baseline,
25 for Veto and 77 for Repeat. Timing matches cannot establish causality.

## Can a weak second sound survive?

Insert a +12 dB impulse followed by one at one quarter of its amplitude.
Each row has 640 scheduled pairs. The corresponding control contains
only the first impulse on the identical bed. Entries for Baseline and
Repeat give second matches / second matches absent in that control.
Lost and gained count paired differences in second matches, including
coincidences. The last column requires both targets to match.

| Gap ms | Baseline | Veto second | Repeat | Lost / gained | Both, baseline → repeat |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 60 | 475 / 275 | 154 | 480 / 346 | 6 / 11 | 410 → 457 |
| 80 | 443 / 220 | 128 | 460 / 295 | 1 / 18 | 392 → 448 |
| 100 | 355 / 177 | 132 | 402 / 227 | 7 / 54 | 303 → 382 |
| 150 | 429 / 220 | 144 | 418 / 269 | 22 / 11 | 373 → 400 |

Unlike the [previous study](omnia-low-frequency.md), these pairs have a background.
Of 36 lost second matches, 31
were already matched in the baseline first-only control. Five losses
remained without that coincidence (two at 100 ms, three at 150 ms).
The aggregate gains do not establish that every weak change survives.

## Changes in the periodic source itself

For seven periodic families and eight seeds, change the gain once per
second through 0, 1, 2, 1, 4, 1, 0, 1. In the mixed family leave the
independent noise running. Compare mean squared public 1,024-window
level over 300 ms on either side, excluding the nearest 50 ms. Clip
power at 1e−12 for reporting dB. Large ratios against digital silence
depend on this floor. The three columns count an attack within ±25 ms
of each change out of 56. Only increases are attack targets.

| Change | Median level change dB | Baseline | Veto | Repeat |
| --- | ---: | ---: | ---: | ---: |
| Start | +69.52 | 56 | 56 | 56 |
| Gain ×2 | +5.99 | 38 | 2 | 45 |
| Gain ÷2 | −6.01 | 19 | 2 | 19 |
| Gain ×4 | +12.05 | 43 | 2 | 53 |
| Gain ÷4 | −12.03 | 12 | 2 | 13 |
| Stop | −69.54 | 6 | 2 | 6 |
| Restart | +69.54 | 56 | 56 | 56 |

All 56 stops showed a level decrease (at least 14.84 dB). A rising-power
detector has no offset label. The six baseline peaks near a stop are
not evidence of six correctly identified stops. Conversely, a missing
peak does not imply an inaudible stop. The median absolute timing errors
for start and restart were 5.17 and 3.17 ms for all three methods.
A single gain change can be masked by beats even in a level comparison.

### A second periodic source starts while another runs

Switch on a 37 Hz tone with second harmonic amplitude .3 for 800 ms
four times over harmonics, multiple components, beats or the mixed bed.
Use eight seeds, giving 128 starts and stops at each added RMS ratio.
These signals model a change of state only. They are not appliance
measurements. Counts in parentheses are matches absent from the
corresponding unchanged background. Timing tolerance remains ±25 ms.

| Added dB | Start baseline | Start Veto | Start Repeat | Repeat lost vs baseline | Median level change on / off dB |
| ---: | ---: | ---: | ---: | ---: | ---: |
| −6 | 52 (9) | 12 (2) | 51 (22) | 3 | +0.97 / −0.96 |
| 0 | 59 (21) | 9 (2) | 59 (34) | 1 | +3.01 / −3.01 |
| +10 | 94 (51) | 13 (6) | 99 (73) | 1 | +10.42 / −10.43 |

On the unchanged beds alone there were 56, 11 and 33 matches at those
128 scheduled start times for Baseline, Veto and Repeat. A weak additional
source can be hard to distinguish from coincident peaks. For stops, the
baseline produced 57, 45 and 36 nearby peaks and Repeat produced 51, 39
and 31. Their unchanged controls produced 48 and 31. A downstream display
can follow the signed level and band trajectories to show a source ending
without treating an attack index as an offset or inferring source identity.

## Streaming and cost

Apple M4 Pro, native Python 3.13.18 with NumPy 2.5.5 and Node 24.24.0
with Pyodide 0.28.3 and NumPy 2.2.5. Replay the seed-3, 80 ms impulse
pair fixture for each background below. Measure the isolated detector
including timing bookkeeping, excluding audio capture, resampling and
the public spectral path. Take the median of five runs after one warmup.
The table shows elapsed ms per eight seconds with 256-sample blocks.
Delay is the p95 simulated input-block arrival relative to frame center
plus measured push time, excluding the final flush. Each pair of values
is native / Pyodide.

| Background | Baseline ms | Veto ms | Repeat ms | Baseline delay ms | Repeat delay ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| Sine | 27.75 / 53.77 | 29.45 / 59.79 | 30.13 / 59.33 | 23.27 / 23.31 | 23.30 / 23.38 |
| Multiple | 25.94 / 50.88 | 31.79 / 59.17 | 31.63 / 58.89 | 23.26 / 23.30 | 23.30 / 23.37 |
| Mixed | 27.58 / 50.80 | 26.54 / 52.61 | 26.69 / 53.22 | 23.27 / 23.30 | 23.27 / 23.32 |
| Noise | 26.03 / 50.13 | 25.84 / 51.30 | 27.59 / 51.01 | 23.26 / 23.30 | 23.27 / 23.31 |

The long history adds no future samples. All decisions require 512 future
samples (23.22 ms). Runtime depends on candidate density. At 2,048 samples
per block, the multiple-component case took 4.47 → 7.97 ms native and
8.33 → 15.06 ms on Pyodide, with Repeat p95 delays of 104.58 and 104.66 ms.
Small timing differences are sensitive to run variance. No live capture
or device latency was measured.

On the eight seed-3 pair clips, each method reproduced whole-clip indices
with 127, 256, 257 and 4,096 sample pushes and final flush. All 24 peak
lists matched across runtimes. Accuracy tables use native Python.

## Decision and next experiment

Preserve the full acoustic measurements and current peak list. A hard
periodicity veto discards substantial changes even when they are strong.
Repeat is more selective but leaves many peaks on beating and multi-tone
inputs, and it exchanges some baseline matches for others. There is no
basis here for a universal suppression rule.

For further development, compare descriptive evidence such as past
similarity and prediction error alongside the unchanged peaks. Evaluate
state changes separately from attacks with signed power differences and
explicitly scheduled fades and abrupt stops. Test the failure cases with
multiple simultaneous periods, varying background levels and timings.
Whether a repeating pattern should be highlighted, attenuated in a
visualization or ignored belongs to the application. No new API is proposed
for release on this evidence alone.

## Reproduction

Run from the project root with NumPy. Node uses the sibling Pyodide
runtime described in the streaming study. All generated data are local.

```sh
export PYTHONPATH=src
mkdir -p results
for task in evaluate changes overlap check runtime
do
    python benchmarks/omnia_periodic.py "$task" > "results/periodic-$task.jsonl"
done
cat results/periodic-evaluate.jsonl results/periodic-changes.jsonl results/periodic-overlap.jsonl | python benchmarks/omnia_periodic.py summary
node benchmarks/wasm.mjs sonivestigia omnia_periodic check
node benchmarks/wasm.mjs sonivestigia omnia_periodic runtime
```
