# Omnia 0.2.0 independent evaluation protocol v1

[← README · Documentation](../README.md#documentation) · [Release checklist](release-0.2.0.md)

**Closed pending approval.** This protocol fixes the decision rule for the
current Omnia attack detector. No independent data have been generated or
scored for this document. Passing supports a claim about isolated synthetic
attacks and four specified controls only. It cannot establish accuracy on
recordings, identify sources or decide which sounds to remove.

## P0 — permission to start

Complete every item in a dated run record before generating, inspecting or
hashing any reserved input. Record the reviewer and evidence for each item.

- [ ] Identify a clean candidate commit, installed wheel SHA-256, protocol
  revision, generator and scorer hashes, OS, hardware, Python and NumPy
  versions. Pin the RNG implementation and numerical environment. Archive
  the command line, lockfile and empty report template.
- [ ] Check Core and Mono compatibility first. Run the Omnia unit and
  regression suites, [physical checks](omnia.md#1-verify-physical-and-numerical-behavior)
  and streaming checks on development fixtures. Resolve missing tests,
  numerical failures and unexplained runtime differences before opening.
- [ ] Confirm the installed public batch API with all outputs at the input
  rate. Use native Python as the primary scorer. Fix 22,050 Hz analysis,
  hop 256, spectrum 1,024, rise 512, history 43 hops, score strictly above
  5, one-hop lookahead and four suppressed hops. No external resampling,
  gain adjustment, filtering, trimming or postprocessing.
- [ ] Review a separate single-configuration runner on seeds 0–19 only.
  Reproduce development counts and test exact ±25 ms, just outside,
  ties, duplicates, empty detections, negative exposure, threshold equality
  and rejection of missing or repeated rows. Never run the window search
  on reserved seeds.
- [ ] Audit source IDs, generator lineage and prior experiment logs for
  contamination. Group all rates, gains, families and backgrounds sharing
  a seed together. Exclude development sources and derivatives, stress
  probes and all recordings. Resolve the [exploratory listening review](release-0.2.0.md#evidence-and-user-facing-limits)
  or record a reviewed deferral with synthetic-only claims.
- [ ] Record explicit authorization for this exact candidate and protocol.
  A commit, CI run or publication plan alone cannot open the split.

## Frozen population

Use [windows.py fixtures](../benchmarks/windows.py) in its original yield
order, one complete call per input rate and seed. Preserve RNG draw order
and shared noise. Generate once after authorization. Feed mono little-endian
float32 PCM to the installed package. Preserve original integer start samples
before conversion to seconds. Hash the input bytes before analysis.

| Population | Cross product per seed and rate | Clips | Exposure |
| --- | --- | ---: | ---: |
| Isolated | impulse, 5 ms rise noise burst, 440 Hz decay × quiet, +20 dB, +10 dB | 540 | 9,720 starts |
| Negative | tone, rising tone, stationary noise, varying two-tap filter | 240 | 40 minutes |

Use seeds 100–119 inclusive and 22,050, 44,100 and 48,000 Hz. Each clip
lasts exactly 10 seconds. Expect 780 distinct keys and 20 seed groups.
Shared variants are paired observations. Do not claim 780 independent
sources or pool development observations into these totals.

- Keep the 18 jittered starts per positive clip. Round to nearest input
  sample with ties to even, then advance exact hop coincidences by one
  input sample. Assert off-grid starts, at least 250 ms spacing and at
  least 500 ms edge margins. Score the entire clip including startup and
  flush. Do not discard early or late predictions.
- Retain first-50-ms RMS normalization with Python round(0.05 × rate)
  samples, the shared noise bed and final positive peak scaling to 0.8.
  Quiet has no added bed. Keep the generator's 0.1 negative multiplier.
- Preserve frequency 220 + seed Hz and phase seed radians for tone and
  ramp. This yields 320–339 Hz versus 220–239 Hz in development. Reusing
  both the frequency and phase grid would duplicate deterministic inputs.
  The shift confounds direct comparisons between splits. Report it.
- The filter mixes noise with its one-sample circular delay using weight
  0.25 × (1 − cos(2π × 0.2 × t)) on the delayed sample. Preserve the
  wrapped first sample. This tests gradual spectral change only.

## Matching and decisions

Use attack frame indices after full analysis. For frame k, reference
sample s and input rate r, set d = k × 256 × r − s × 22050.
Accept a pair when 40 × |d| ≤ 22050 × r. Signed error in milliseconds
is 1000 × d / (22050 × r). Positive means late. Do not compensate for
delivery delay. Match within each clip only, maximizing cardinality then
minimizing total absolute error. Reference neighborhoods are disjoint,
so take the closest eligible prediction, breaking ties by earlier frame
then original index. Each match contributes one TP. All other detections
count as FP and unmatched starts as FN.

Pool raw positive counts before dividing. Precision = TP / (TP + FP),
recall = TP / (TP + FN), F1 = 2TP / (2TP + FP + FN). Report undefined
ratios as N/A. Compute signed median bias and median and p95 absolute
errors over matched events only, using linear quantiles at index (n−1)q
in sorted zero-based order. Negative detections have their own denominator.

| Required gate | Inclusive pass criterion |
| --- | --- |
| All positive clips | Pooled F1 ≥ 0.90 |
| Each of impulse, burst and decay | Recall ≥ 0.80 separately, at least 2,592 of 3,240 starts each |
| All matched positive events | Median absolute error ≤ 12 ms |
| All negative clips | ≤ 1 FP/minute, at most 40 detections in 40 minutes |

Compare before rounding. **Pass** requires complete valid evidence and
all four gates. **Fail** if any gate misses on a valid run. **Invalid**
if provenance, coverage, execution or required metrics are incomplete,
including no timing matches. Both fail and invalid block release.
Per-cell breakdowns, p95 and bias are mandatory reporting fields without
additional cutoffs. An unexplained implementation defect blocks release
even with passing aggregate scores.

## Run record and disposition

1. Save a manifest keyed by seed, rate, family/control and bed with source
   group, sample count, dtype, PCM SHA-256, reference sample list and
   generator hash. Validate all keys, counts and isolation before scoring.
   Stop on unexpected duplicates or overlap. Preserve the manifest digest.
2. Save predictions, matched pairs, signed errors and unmatched indices
   per key. Report 27 positive cells by rate × family × bed with clips,
   references, TP/FP/FN, precision, recall, F1 and timing summaries.
   Include family totals and pooled totals. For 12 rate × control cells,
   control totals and pooled negatives give seconds, FP and FP/minute.
3. Record each gate's numerator, denominator or timing sample count,
   measured value, cutoff, verdict and reviewer. Attach failures and logs.
   Show [development baseline](omnia-validation.md), [low-frequency stress](omnia-low-frequency.md)
   and [periodic mixtures](omnia-periodic.md) separately. Close pairs,
   stops and exploratory listening never enter these denominators.
4. Score once. Archive partial runs. A documented infrastructure interruption
   requires fresh approval to resume unchanged inputs and code with an
   audit trail. Never select the better of multiple runs. If results inform
   tuning, scoring changes or scope revisions, retire the split and register
   fresh independent inputs before claiming another independent result.
5. A pass permits continuing the [P1 release review](release-0.2.0.md#p1--release-decision-on-the-frozen-candidate).
   Runtime parity, resource bounds, upgrade checks and artifact verification
   remain separate requirements. Publication needs separate approval.
