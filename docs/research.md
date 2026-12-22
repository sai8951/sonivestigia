# Real-time voice analysis in browsers

[← Back to README · Documentation](https://github.com/sai8951/sonivestigia/blob/main/README.md#documentation)

## Scope

This focused review asks which systems analyze live voice **in a browser**
using a signal-processing method that can run without a trained neural
network. The comparison concerns the documented analysis path. A browser
interface alone does not establish where a system computes its features.
The studies below provide context for Sonivestigia. For the original YIN
paper and other foundations, see [foundational references](provenance.md).

## Two browser voice systems

### Singing pitch feedback

Fredrik Werner Wasström (2025), [Real-time pitch detection for singing using
frequency-domain methods and the Web Audio API](https://www.doria.fi/handle/10024/192970),
master’s thesis, Åbo Akademi. [Full text, chapters 4–6](https://www.doria.fi/bitstream/handle/10024/192970/wasstrom_fredrik.pdf?isAllowed=y&sequence=3).

Wasström uses an AudioWorklet to deliver samples for JavaScript pitch
analysis. The harmonic product spectrum (HPS) combines evidence from
harmonically related spectral peaks. Tests with recorded choir singers
show how the number of HPS iterations affects octave errors across registers.
The live feedback task and the evaluation on recordings are separate.

Mono estimates a period with an FFT-assisted YIN difference function.
It also checks spectral peaks for weak pitch candidates in whisper mode.
Both approaches use frequency information. The important distinction is
what determines the candidate pitch. An informative comparison would count
octave errors separately from smaller pitch errors by vocal register.

### Speech resonance feedback

Tara McAllister et al. (2025), [Accessible Delivery of Visual-Acoustic
Biofeedback for Speech Sound Disorder](https://www.isca-archive.org/interspeech_2025/mcallister25b_interspeech.pdf),
Interspeech 2025, section 3.1.

The staRt demonstration describes a JavaScript implementation in Chrome.
It estimates a linear predictive coding (LPC) spectrum using Levinson–Durbin
recursion, then picks local peaks for visual feedback during articulation.
The authors discuss browser gain control, echo cancellation and the cost
of tracking resonances. Some interactive features were still being ported
from iOS at publication.

Mono optionally smooths the log power spectrum and locates two broad peaks.
It uses them to assess voice continuity through a breath and to help identify
articulated unpitched sound. These peaks have no established equivalence to
the LPC display or to clinical formant measurements. Browser capture settings
matter because gain changes affect Mono's fixed RMS thresholds.

## Library context

Albin Correya et al. (2020), [Essentia.js: a JavaScript Library for Music
and Audio Analysis on the Web](https://archives.ismir.net/ismir2020/paper/000260.pdf),
ISMIR, sections 3.1–3.2. This earlier WebAssembly library demonstrates
real-time audio feature extraction with Web Audio. Its probabilistic YIN
example is offline. It provides a useful architecture comparison without
establishing a live vocal event pipeline equivalent to Mono.

## What distinguishes Mono

Browser DSP, WebAssembly, model-free pitch estimation and live resonance
feedback all have precedents. The distinctive engineering choice here is
how the following capabilities work together.

- One NumPy implementation serves native Python and Pyodide. The host
  supplies mono PCM and controls capture, transfer and display.
- A shared frame clock aligns raw measurements, corrected contour parts
  and final events. Features-only use bypasses segmentation. Event-only
  use skips vibrato separation. Subscriptions share the analysis pass.
- A sustained note can span multiple contour callbacks while remaining
  one event. Bounded context limits retained history even without rests.
  Callers retaining outputs must account for their own storage.
- Breath and unpitched articulation are represented alongside pitch.
  Missing F0, silence and articulated unpitched sound have different meanings.

This combination is a design distinction within the reviewed work.
The review does not establish priority, algorithmic novelty or superior accuracy.

## Evidence and open comparisons

- **Throughput and latency.** The [local profiles](phase1.md) use native
  Python and Pyodide hosted by Node. They measure processing and simulated
  capture timing. A real-time factor below one alone cannot establish
  interactive response on a phone. Mono batches up to 32 frames and uses
  future context for event decisions. A boundary may wait about 0.74–2.23 s
  of analyzed audio even when the final flush is fast.
- **Accuracy.** Compare HPS and Mono on the same annotated monophonic
  recordings. Report cents error, octave errors, voiced recall and false
  positives by register and breathiness. Evaluate unpitched classification
  and event timing with independent annotations. Agreement with offline
  analysis alone measures consistency.
- **Browser evaluation.** On the same devices and PCM, record sample rate,
  microphone processing, first feature time, event lag, backlog, peak memory
  and stop-to-final-event time. Report cold startup separately. No direct
  cross-system performance ranking follows from the cited studies.
