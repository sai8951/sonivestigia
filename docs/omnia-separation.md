# Omnia 0.2.0 evaluation data separation review

[← Release checklist](release-0.2.0.md) · [Frozen protocol](omnia-evaluation.md) · [Development rehearsal](omnia-rehearsal.md)

**2026-12-23 UTC — repository and available local evidence reviewed.**
No use of the reserved split was found in the reviewed evidence. Seeds
100–119 remain reserved for the authorized independent run. No reserved
PCM, reference positions, input hashes or predictions were generated or
inspected during this review. Opening the split remains on hold.

## Scope and source inventory

Reviewed `dev/v020` at `ef15be83cdabb55cb52883be067740e52035fbe6`,
confirmed equal to the fetched remote branch. Examined the tracked fixture
callers, their history including the former Texture benchmarks, development
records in `dist/p0-020/development/`, and available experiment scripts
and logs in `results/`. Consulted the Sonus Pictus Phase 0 records at
`4d419fd83ef9a8f9196e90837646e1793f75af44` and the earlier Mono evidence
without altering either reference repository or decoding recorded audio.

| Source or experiment | Source grouping and lineage | Disposition |
| --- | --- | --- |
| [Window search](omnia-windows.md), [public accuracy](omnia-validation.md), [rehearsals](omnia-rehearsal.md) | `windows.fixtures`, introduced in `87752ef`, uses seeds 0–19 at all three rates. The original Texture public-accuracy loop and current Omnia loop use the same range. | Exclude the entire 20-seed population and all resampled, gain-adjusted and other variants. |
| [Low-frequency experiments](omnia-low-frequency.md) | Original window fixtures 0–19; additional mixed and paired fixtures 0–7, deterministic frequency, amplitude and phase sweeps. | Exclude the entire study, including close pairs and all candidate decisions. |
| [Periodicity and mixture experiments](omnia-periodic.md) | Background seeds 0–7, schedule RNG seeds 2000–2007, parity/performance seed 3, and derived mixtures, pairs, transitions and overlaps. Six saved grid/transition/overlap logs had explicit seeds only in 0–7. | Exclude the entire study and its derivatives. |
| [Streaming](omnia-stream.md), examples and unit tests | Dedicated noise, tone, silence, impulses and partition probes. Omnia streaming uses seed 7 for noise and 13 for block partitions. The original accuracy grid is reused. Mono synthetic tests use other fixed seeds; the saved local noise study uses 0–31. | Exclude all regression, performance and exploratory synthetic inputs. No reserved seed was found in the reviewed synthesis calls. |
| Earlier private Mono recordings | `recordings.jsonl`, `recordings-check.jsonl`, `tail-recordings.jsonl` and `callback-recordings.jsonl` each contain the same three file references, repeated across modes. Related sweep logs are derived views. [Historical review](validation-0.1.0.md) reports two private recordings. | Exclude all referenced sources, sessions, shifted intervals and other transformations regardless of the historical subset reported. |
| [Omnia exploratory recordings](omnia-validation.md#exploratory-review-of-25-recordings) | First eight Sonus Pictus takes (including their prior Phase 0 analysis), thirteen subsequent takes, four startup comparison takes. These are source batches with potentially shared speakers, devices and environments. | Exclude all 25 takes, the complete capture sessions and all alternate decodes, channel/rate conversions, crops, priming corrections, replays and related analyses. |

The first eight recordings are a reuse of the Sonus Pictus exploratory
set. Their appearance in both projects does not create eight additional
sources. The 25 decoded arrays were previously reported distinct, but
capture-session independence is unknown. The exclusion applies to the
whole recording population, including earlier private or reference-project
audio. Recording IDs, private paths, audio and per-recording traces stay
outside Git. No recorded material enters the synthetic frozen generator.

The tracked tree and reachable file history contain no files with the
reviewed audio or numerical dataset extensions. The local working-tree
scan found only numerical files under
build-environment libraries and the saved development manifest, predictions
and report as evaluation JSON records. The window and low-frequency logs
include condition aggregates without individual PCM hashes. Their source
lineage and entire study populations therefore define their exclusions.

## Development manifest verification

Reviewed the existing files without recreating PCM. The frozen environment
was used to run the current `omnia_evaluate.report` on the saved manifest
and predictions. Its validation accepted the complete development grid,
metadata, reference spacing, manifest digest and matched-pair records. All
recalculated report fields matched the saved report.

| Check | Observation |
| --- | --- |
| Full keys | 780 unique `(seed, rate, family/control, bed)` keys, 540 positives and 240 controls |
| Source groups | Exactly 0–19, 39 rows per group; row group equals seed |
| Rates and conditions | Three rates, nine positive and four control conditions per rate and seed |
| Positive reference lineage | Same integer starts across all nine positive variants of each seed and rate |
| Input format and distinctness | Ten seconds each, `<f4`, 780 distinct recorded PCM SHA-256 values |
| Generator identity | Every row names the current `windows.py` digest `0c91423a7b654fd4ee6f333f0118d0754a93373dda101ec62343ddc46c57028b` |
| Prediction linkage | All 780 prediction rows carry the corresponding manifest metadata and the saved manifest/prediction file digests match |
| Reserved group intersection | Empty, based on the group identifiers alone |

Preserve these development files for the cross-manifest check on the
authorized run. The table records the hashes of the retained files,
including the manifest containing all 780 excluded PCM hashes.

| Local file under `dist/p0-020/development/` | SHA-256 |
| --- | --- |
| manifest.json | `0e8709d2ace5b4aa93b783cb60dd6a1670748e22d1dad341c04d9ac2458b29ed` |
| predictions.json | `aa3faad7dd5bf8fd45659faf8b9830f16318cb81bc16578aaba6fa6b4b89776a` |
| report.json | `e5843cae087fd9808502748ce199cabf02644c8488f54e36c1d5f496d5d68912` |

The retained report identifies the original frozen scorer
(`4b0f6ffce183380e9f80a4273fb57b0b7468b695266015602123fc04291e28dd`),
which matches the candidate checkout. The current report renderer
correctly rejected that older scorer digest. Recalculating the saved
development records with the current scorer
(`45f3a38097d1ddf2a329c7ed6558e762c8e06875c38196b8c73bec9c035c9ecc`)
confirmed unchanged metrics without overwriting the original artifacts.

## Independent reservation and remaining checks

The [frozen protocol](omnia-evaluation.md#frozen-population) groups the
independent synthetic population by seed across all rates, families and
beds. Its 20 reserved groups (100–119) are disjoint from all recorded
development groups. The generator constructs inputs from the seed,
synthetic templates and RNG draws, with no recording/file input. Shared
noise, starts and variants within a seed are dependent observations. The
deterministic tone and ramp retain the seed-dependent frequency and phase
shift (320–339 Hz versus 220–239 Hz in development). This ensures the
different split also changes those controls, while limiting direct
comparison across splits. The protocol and generator were left unchanged.

The current runner has a development-only generation command, and the
reserved range in the blank report is configuration metadata. This review
establishes the separation of known sources and the saved development
manifest. It cannot establish absence of undocumented external runs or
compare actual reserved PCM bytes before generation. Before authorization,
the maintainer must confirm the prior-run/source inventory is complete for
the intended evaluation and record the review in the dated run record.

After explicit authorization, and before calling the analyzer, the final
execution path must perform the following checks.

1. Verify the retained development manifest against its digest above and
   validate its complete grid. Collect any additional available excluded
   input hashes and record the excluded source/session lineage.
2. Generate the frozen independent population once. Validate the exact
   reserved key grid, grouping, generator digest, format, sample counts,
   original starts and within-manifest uniqueness. Require 780 keys and
   20 groups. Check that no development key or source group appears.
3. Compare the new PCM SHA-256 set against all retained exclusion hashes,
   including the 780 development hashes. Require an empty intersection.
   Exclude stress and recording derivatives by generator/source lineage
   as well as available hashes. Stop on unexpected overlap or unknown
   provenance, preserve the evidence and record an invalid run. Do not
   remove, substitute or tune individual inputs to salvage the split.
4. Record the inventory, approval, invocation and manifest digest in the
   dated run record before scoring. The final independent invocation and
   its rehearsal on development fixtures remain separate P0 work.

The [independent report](omnia-report.md) remains blank. No release gate
has been evaluated on the reserved population.
