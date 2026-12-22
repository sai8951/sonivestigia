# Sonivestigia Texture research plan for 0.2.0

[← Back to README · Documentation](https://github.com/sai8951/sonivestigia/blob/main/README.md#documentation)

**Status** — Proposed experiments and release criteria. No release validation results
have been collected yet. The numerical targets below are engineering decisions
to review on development data before opening the held-out set.

## Research question

Can we track how sound changes without first deciding whether it has a pitch?
Consider a steady hiss, the same hiss fading in, a filter sweeping across it
at constant level, and a clap over it. A useful measurement should distinguish
a level change, a redistribution of energy and a brief attack.

For this release, **texture** means the time course of energy across frequency
bands, its concentration within the spectrum, and how quickly those patterns
change. The unit of observation is a sequence of frames. Two clips can have
the same average spectrum while one pulses and the other stays steady.
Preserve the sequence so applications can choose their own observation window.

[McDermott and Simoncelli (2011)](https://doi.org/10.1016/j.neuron.2011.06.032)
studied perception using statistics of auditory channels and their modulations.
This motivates measuring both frequency and time. Our linear FFT bands are a
simpler engineering approximation. We make no claim of perceptual equivalence,
source recognition or a universal scale of roughness.
[Bello et al. (2005)](https://ieeexplore.ieee.org/document/1495485/)
describe several kinds of onset evidence. We will test level rise and spectral
change separately before deciding whether to combine them.

## Release boundary

Ship a NumPy-only `sonivestigia.texture` module for one-dimensional mono PCM.
Support batch analysis and streaming with bounded history, frame callbacks
and discrete attack timestamps. Include a runnable example, API documentation,
reproducible fixtures and a validation report for native Python and Pyodide.
Keep the existing Mono API, thresholds and results unchanged. No F0, voicing
decision, trained model, rendering code or application dependency is required.

Defer event ends and durations, source separation, environmental labels,
perceptual ratings, modulation filter banks and multi-F0 tracking. A detected
attack marks a local change. It does not establish an event boundary or
identify a sound. Phase 2 continues after 0.2.0.

## Measurement protocol

Use the [Core input and frame clock](https://github.com/sai8951/sonivestigia/blob/main/docs/api.md#input-and-clock).
Resample once to 22,050 Hz. Center frame i at sample 256i, zero-pad the
edges and apply a 1,024-sample periodic Hann window. The hop is about
11.61 ms and the window about 46.44 ms. Keep every frame, including silence.
Report input rate with the result. Frequencies above the source Nyquist
carry no reliable information. Compare recordings over shared bandwidth only.

For window w and samples x, compute X = rfft(w x). Define bin power
P[k] = c[k] |X[k]|² / (1024 sum(w²)), with c = 1 at DC and Nyquist and
2 elsewhere. Total E = sum(P) equals the window-weighted mean square.
Use float64 for reference calculations. With E above 1e-12 relative to
full scale squared, set p = P/E. The floor is a numerical convention.

| Measurement | Definition and units | Expected response |
| --- | --- | --- |
| Level | sqrt(E), linear full-scale units | Doubling gain doubles level |
| Band power | Sum P by bin center in each band, full scale squared | Doubling gain quadruples power |
| Band share | Band power divided by E | Stable under uniform gain |
| Centroid | sum(frequency × p), Hz | Rises as energy moves upward |
| Flatness | Geometric mean of (p + 1e-15) divided by its arithmetic mean | Higher for broadband noise than a sinusoid |
| Spectral change | Half the sum of absolute differences between successive p vectors, 0 to 1 per hop | Responds to redistribution at fixed level |
| Level rise | Positive part of the difference of successive 10 log10(max(E, 1e-12)) values, dB per hop | Responds to sudden gain increases |

Start with band edges in Hz of 0, 125, 250, 500, 1000, 2000, 4000,
8000 and 11025. Include the lower edge of each interval and include Nyquist
in the last. These are convenient reporting bands. The lowest band has only
six bin centers. Report leakage near edges and avoid sub-bin precision claims.

At or below the floor keep measured level and powers, flag the frame inactive
and return NaN for shares, centroid and flatness. Spectral change is zero
unless both frames are active. First-frame differences are zero. Preserve
level rise from silence. Report edge frames separately in accuracy tests.

Mono uses magnitude weighting for centroid and flux. Texture uses power.
Share the clock and resampler, and consider sharing window or FFT code only
after regression tests demonstrate unchanged Mono results.

## Attack experiment

Compare three candidates on identical audio and the same peak picker.
Use level rise alone as the baseline, spectral change alone as an ablation,
and their combination. For each cue subtract the median of the previous
43 hops and divide by the larger of its median absolute deviation and a
floor (initially 1 dB or 0.02 change units). Clip negative scores to zero.
Use available history at startup and zero median and deviation for empty
history. The combined candidate takes the larger score. Suppress inactive
frames. Test thresholds 3, 5 and 8 on development data only.

Emit the first maximum of a plateau above threshold using one hop of
lookahead. Require score greater than the left neighbor and at least equal
to the right. Treat missing neighbors as zero. After emitting, suppress the
next four hops. Timestamp the peak by frame center, independently of delivery
time. Flush the last pending peak once at finish. Document missed closely
spaced attacks and false triggers on smooth sweeps.

Select the highest development F1 among candidates meeting the false alarm
budget. Prefer level rise alone within 0.01 F1 of the best. Freeze the
detector, parameters and fixture manifest before evaluation. If no candidate
qualifies, revise the experiment before release.

## Validation design

### 1. Verify physical and numerical behavior

Generate deterministic fixtures with NumPy. Store generator settings, seeds,
sample counts and PCM hashes. Compare against an independent direct DFT on
short frames and time-domain weighted mean square. Use unpadded interior
frames for stationary measurements and test padding separately.

| Fixture | Proposed pass condition |
| --- | --- |
| Zeros, single sample, sub-floor inputs | Expected frame count and inactivity, defined NaN mask, no silent triggers |
| Bin-centered tones inside each band | Centroid within one bin for interior tones away from DC and Nyquist, dominant band correct |
| Sweep across band edges | Band powers sum to E within 1e-6 relative or 1e-12 absolute, document leakage |
| Same PCM scaled by 0.5 and 2 without clipping | Level and power ratios within 1e-5 relative, shares and change within 1e-5 absolute on active frames |
| Equal-RMS low and high tones, fixed-seed white noise | Centroid orders the tones, median flatness higher for noise than either tone |
| Steady and 4 Hz amplitude-modulated copies of a tone | Strongest non-DC level modulation within 0.25 Hz of 4 Hz over eight seconds, stable dominant band |

### 2. Measure detection and generalization

Generate 10-second clips at 22,050, 44,100 and 48,000 Hz. Use seeds 0–19
for development and 100–119 for evaluation, per condition. Keep all rate
and gain variants of one source in the same split. Place attacks off the
hop grid, at least 250 ms apart and 0.5 s from either edge. Include impulses,
5 ms attack noise bursts and percussive decays over silence and steady noise
at +20 and +10 dB signal-to-noise ratio measured over the first 50 ms.
Ground truth is the scheduled start sample. Test slow ramps, steady tones,
stationary noise and smooth filter sweeps as separate negative controls.
Probe pairs 20–150 ms apart separately to characterize resolution.

Match detections to references one-to-one within ±25 ms, maximizing match
count then minimizing total absolute error. Count duplicates as false
positives. Report precision, recall, F1, signed timing bias, median and
95th percentile absolute error by condition and rate. For negative clips
report false positives per minute. Proposed gates are pooled F1 ≥ 0.90
on isolated attacks, recall ≥ 0.80 for each attack family, median absolute
error ≤ 12 ms and ≤ 1 false positive per minute across negative controls.
Publish the baseline alongside the selected detector, including failures.

For an exploratory listening check, use at least three independently
recorded clips each of rain, friction, breath and claps with documented
permission. Keep recordings separate from tuning. Have two listeners mark
clear attacks independently, report agreement within ±25 ms and inspect
disagreements against the contours. Separate ambiguous changes from consensus
attacks. Report observations by recording. Synthetic scores alone cannot
establish real-world accuracy. Keep private audio out of the distribution.

### 3. Verify streaming and compatibility

- Feed identical PCM in one block, one sample at a time, random partitions
  and blocks of 255, 256 and 257 samples. Include attacks at block boundaries,
  silence gaps and partial final hops. Require identical indices, masks and
  attack lists within each runtime. Compare finite outputs at relative
  tolerance 1e-5 and absolute tolerance 1e-7. Check callback order and flush.
- Run the same fixtures in native Python and Pyodide. Require matching frame
  counts and masks, the same numerical tolerances and attack counts with
  timestamps within one hop. Investigate every threshold disagreement.
- With retention off and a discarding callback, compare 1, 10 and 60 minutes
  at fixed block size. Assert fixed bounds on buffered samples and history.
  Record peak memory, throughput and p95 callback delay on named hardware.
  Require processing time below audio duration in both runtimes after warmup.
  Separate compute time from 512 samples of window lookahead, one peak hop,
  resampling delay and batching.
- Run the existing Mono suite and compare the 0.1.0 reference fixtures before
  and after any shared-code change. Block release on a Mono regression.

## Implementation order and release decision

1. Build fixtures and independent reference measurements. Freeze units,
   silence policy and band edges after checking leakage and gain invariance.
2. Implement batch features, then incremental output on the same clock.
   Demonstrate partition invariance before tuning attack detection.
3. Compare detectors, freeze settings and evaluate the held-out cases once.
   If tuning resumes, reserve fresh evaluation data and record the change.
4. Publish a report with fixture hashes, environment, settings, per-condition
   results, real-audio observations and limitations. Verify the example and
   packaged API in clean installs. Apply the existing release checklist.

Release 0.2.0 when the measurement, attack and compatibility gates pass
and the report is reviewable. A failed detector gate calls for another
experiment or an explicit scope revision. Keep roadmap boxes open until
the corresponding work is verified.
