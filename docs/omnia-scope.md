# Omnia 0.2.0 — proposed release scope

[← Roadmap](roadmap.md) · [Descriptor research design](omnia-descriptors.md) · [API](omnia-api.md)

**Release the current functional scope once its existing
validation gates are met.** Keep the current attack detector. No candidate
descriptor in this proposal is required to ship 0.2.0. Release approval and versioning
remain separate decisions.

## What users should be able to do

- Measure the level, spectral distribution and evolution of a single-channel
  mixture, including several simultaneous sources, without requiring a pitch.
- Locate relative short-window rises with the current 512-sample detector.
  Preserve the first qualifying local peak, current threshold and suppression.
  Return its absolute frame index without assuming a source or duration.
- Request only the results needed, process a complete recording or push
  arbitrarily partitioned blocks on the shared 256-sample clock, and finish
  without losing the last partial hop. Keep bounded analysis history for
  streaming clients that discard results.
- Run with NumPy in native Python and Pyodide while maintaining the existing
  Mono API and behavior. Evaluate Omnia against its own measurement contract.

The [current output list](omnia-api.md#select-outputs) documents the
interface. Its length is incidental. A future addition should be justified
by the measurement it enables and the cost it imposes. Documentation,
examples, reproducibility work and corrections to demonstrated contract
violations can proceed within this milestone.

## Research value and release necessity

| Candidate | Research value | Existing route or gap | 0.2.0 decision and later trigger |
| --- | --- | --- | --- |
| Periodicity | High. Characterize sustained waveform cycles independently of voice or source. | Requires PCM. Pitch, flatness and band shares do not recover phase agreement. | Defer. First establish scale dependence, lag ambiguity and affordable optional computation. |
| Recurrence | High for structure at longer and irregular time intervals. | Derivable from stored band trajectories at a chosen scale. | Defer. Start with an example. Promote only if reproducible history and validity handling justify an API. |
| Prediction error | High as a test of what the recent past explains. | A genuine future error needs a predictor, raw target and timing contract. | Defer. Compare with simple predictors and periodicity before committing to one model. |
| Signed level change | High as a low-cost reference for increasing and decreasing energy. | Long-window differences follow from level. Short-window decreases are lost in rise_db. | Use the long-window recipe now. Consider a short signed result later if the time scale demonstrably matters. |
| Offset | High for studying transitions and endings, with substantial semantic uncertainty. | Level and band power support several incompatible boundary rules. | Defer the event contract. Compare sustained falls, low states and censored endings first. |

A first research iteration can pair signed change with the two offset
definitions and study periodicity alongside future prediction error.
Recurrence can proceed from existing trajectories. This ordering follows
data dependencies and does not promise a particular next version.

## Why maintain the existing boundary?

The [window experiment](omnia-windows.md) and [streaming comparison](omnia-stream.md)
support a short detector with a longer spectral path. The
[low-frequency study](omnia-low-frequency.md) and [periodic mixtures](omnia-periodic.md)
show limitations when treating every rise as a separate event. A periodic
sound can itself start, stop or change. Replacing attack selection with
a periodicity veto would discard useful evidence. A descriptive library
can preserve both a measured rise and its context. Applications decide
which aspects to use, display or exclude.

Adding only a signed change now would introduce a scale choice for a
quantity already available at the longer scale. Bundling all candidates
would commit to predictor parameters, search horizons and delayed event
semantics before comparing alternatives. Neither is needed to deliver the
current capability. Reserve source separation, noise removal, labeling,
perceptual judgments and application decisions for separate work.

## What remains before a release decision

1. Review the [existing validation plan](omnia.md#validation-design) against
   the [development report](omnia-validation.md). Keep the original negative
   controls and the later low-frequency stress tests visible separately.
   The original controls cannot establish general immunity to periodic
   fluctuations. If the declared target population changes, revise the
   protocol explicitly before evaluation.
2. Document interpretation limits for periodic power fluctuations, low-level
   relative rises, near-peak suppression, startup and ending behavior. See
   the [technical review and listening deferral](omnia-validation.md#exploratory-review-of-25-recordings).
   An occupied room is a real mixture. Do not label it as silence or infer
   source identity from an attack. Keep recordings and derivatives local.
3. Freeze the current implementation, defaults, input manifest, matching
   rules and gates before a separately authorized independent evaluation.
   Keep development material, earlier exploratory recordings and their
   derivatives out of that set. If tuning resumes, reserve fresh data.
4. Report failures as well as passes, including interoperability, bounded
   memory, callback timing, clean package installation and Mono regression
   checks. Review the [release checklist](release.md) for this version.
   Unmet existing gates require investigation or an explicit scope review.
   New descriptor research is not a substitute for those checks.

This proposal changes no implementation, evaluation data, release metadata
or workflow. It records no new empirical results.
