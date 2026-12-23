# Omnia 0.2.0 independent execution procedure

[← Release checklist](release-0.2.0.md#independent-evaluation-entry-conditions) · [Protocol](omnia-evaluation.md) · [Source inventory](omnia-separation.md) · [Blank report](omnia-report.md)

**2026-12-23 UTC — independent run completed.** The maintainer confirmed
there were no unrecorded external experiments and subsequently authorized
the fixed invocation. The [independent evaluation report](omnia-independent-result.md)
records a valid pass. The earlier development rehearsal below used only
seeds 0–19. The reserved split was opened once in the authorized run.

## Execution path

Use [omnia_run.py](../benchmarks/omnia_run.py) in the reviewed checkout
with the [frozen native candidate](release-0.2.0.md#native-evaluation-candidate).
The existing window generator and matching/scoring rules are unchanged.
The legacy `omnia_evaluate` command still uses development seeds only.
The new entry point requires an explicit split and a new output directory.

1. Check the frozen configuration and blank template, the interpreter and
   wheel SHA-256, the lock and installed versions, the installed package
   Python members against the wheel, RNG identity, runtime and thread
   settings. Require pip check to pass.
2. Validate the retained development manifest against its reviewed digest
   and complete key grid. Archive a copy of that manifest, the source
   inventory, the exact configuration and the blank report in the run
   directory. Record the command, UTC time, environment and evidence hashes.
   For the independent split, check the explicit approval record against
   the run ID and configuration, inventory and template digests before
   generation. Missing or mismatched approval stops the run.
3. Generate one complete split into `data/inputs.pcm` in the original
   generator order. Save `data/manifest.json` and validate the full grid,
   metadata and unique PCM hashes. Before any call to the candidate, check
   the independent source groups and PCM hashes against the excluded
   manifest. A development rehearsal instead requires exact equality with
   the retained manifest digest. Record the manifest and separation result
   before scoring. The inventory excludes other stress and recording
   derivatives by source lineage as well as available hashes.
4. Analyze each clip once at its input rate, using the installed public
   batch API with all outputs. Recheck each PCM entry against its hash
   before analysis. Save predictions and the numerical report using the
   fixed protocol. Recompute and verify the entire report from the saved
   manifest and prediction records, and render all 39 condition cells and
   six numerical gate rows into `report.md`. Record result file digests.
5. Preserve the run directory, including the archived PCM spool (about
   1.19 GB), for review. A valid failed gate yields exit 1 and a complete
   `fail` report. An exception or interruption preserves available PCM,
   manifest and partial prediction records, records `invalid` with an
   error log, and exits unsuccessfully. Do not overwrite an existing run
   directory or generate a replacement split after any failure. Any
   authorized resume must preserve the original input bytes and records
   under the [protocol's interruption rule](omnia-evaluation.md#run-record-and-disposition).

## Development rehearsal on the installed wheel

Run from the repository root, with the local candidate artifacts and
environment already prepared. The following exact command ran under the
reviewed harness files on base commit `4a86370`, starting at
2026-12-23 10:33:40 UTC.

```sh
env -u PYTHONPATH PYTHONNOUSERSITE=1 PYTHONHASHSEED=0 \
  OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 \
  dist/p0-020/env/bin/python -B -m benchmarks.omnia_run \
  --development --candidate dist/p0-020 dist/p0-020/execution-rehearsal-v1
```

The archived run record reports `pass`, all 11 installed Python package
members equal to the frozen wheel, the pinned interpreter and environment,
and a clean pip check. The 1,187,160,000-byte PCM stream represents 780
ten-second clips at the three input rates. A separate readback verified
every archived PCM entry against the manifest and the exact stream length.
The manifest and predictions
are byte-identical to the original candidate rehearsal. The saved numerical
report differs from that rehearsal only in the scorer digest.

| Criterion | Development result | Verdict |
| --- | --- | --- |
| Pooled F1 ≥ .90 | 19,436 / 19,444 = 0.999589 | Pass |
| Impulse recall ≥ .80 | 3,240 / 3,240 | Pass |
| Burst recall ≥ .80 | 3,238 / 3,240 | Pass |
| Decay recall ≥ .80 | 3,240 / 3,240 | Pass |
| Median absolute error ≤ 12 ms | 3.759779 ms (9,718 matches); p95 9.847066 ms | Pass |
| Control FP/min ≤ 1 | 2 / 40 min = 0.05 | Pass |

Verified rejection of an independent invocation without approval before
any run directory or PCM creation. Development-only metadata tests also
reject mismatched run IDs, configuration, inventory and template digests,
missing approval fields, overlapping groups and overlapping PCM hashes
across distinct groups. The simulated overlap stops before analysis and
retains the failed manifest and partial record. Disjoint development
metadata exercised the successful separation check. All 153 tests passed
against the installed candidate with
`dist/p0-020/env/bin/python -I -B -m pytest -q -c /dev/null tests` under
the same environment settings. No reserved waveform was used in any probe.

### Archived rehearsal evidence

All output files remain local under `dist/p0-020/execution-rehearsal-v1/`.
The raw inputs are development data and the previous candidate artifacts
remain intact. The run record includes the exact invocation and references
the archived inventory. The stdout summary agrees with the persisted report.

| File | SHA-256 |
| --- | --- |
| run-record.json | `290f30099ea5fd873cb8d40f30ca74a17189a1dd57a5da0557c15aa67ee07094` |
| configuration.json | `ed1195f750a6c8dce1060da7754ba90c389d5d96f54347b45d3efcd92db9cc02` |
| source-inventory.md | `371fbf061565d834e5e28d5444d02a78f17d6bba8d7aa5418bfd0a999ec4b7dc` |
| blank-report.md | `e9c1f457ac7fefb3dac4f8dda277e52cc791847a6d72b8be36d0dcfcf13a8b76` |
| excluded-development.json and data/manifest.json | `0e8709d2ace5b4aa93b783cb60dd6a1670748e22d1dad341c04d9ac2458b29ed` |
| data/inputs.pcm | `a322caedfdcb003c837a2db907697d9315adf32f9e9a588bfa5f95f27d211021` |
| data/predictions.json | `aa3faad7dd5bf8fd45659faf8b9830f16318cb81bc16578aaba6fa6b4b89776a` |
| data/report.json | `e93fe0214c1f103dd51cd7eadea52e9c99b5b768775de43c53b8d45a794b3d11` |
| report.md | `cec23861df04d15352f11ac337de4a7b88cf38d216889161977c6843f0f116b9` |

## Frozen independent invocation

Review the remaining [P0 entry conditions](omnia-evaluation.md#p0--permission-to-start)
on the installed candidate. Confirm the exact clean harness revision
and the source inventory with the maintainer. The configuration is
serialized as sorted, indented JSON with a final newline. Its independent
version can be calculated from `omnia_report.configuration(Split.INDEPENDENT)`
without touching any reserved PCM. The reviewed hashes are as follows.

| File or configuration | SHA-256 |
| --- | --- |
| benchmarks/omnia_run.py | `ef86126962f9c217a4249b439d62d4cae22a7e801b7ed8e134a78741134482f6` |
| benchmarks/omnia_evaluate.py | `bd85eab89fafe3cb93c8f9dc856c6b9ae2868a0125f279324559e044a1bce151` |
| benchmarks/omnia_report.py | `cf7bae989bd04605a2585e82b36cd443e41736eae1c2331d74fbeb46b015701f` |
| Independent configuration | `2ac3a6307e9db20ba6d5b9155d0845f194cfeac25d2635cb1ef593e1e0cc3dca` |
| docs/omnia-report.md | `e9c1f457ac7fefb3dac4f8dda277e52cc791847a6d72b8be36d0dcfcf13a8b76` |
| docs/omnia-separation.md | `371fbf061565d834e5e28d5444d02a78f17d6bba8d7aa5418bfd0a999ec4b7dc` |

The maintainer explicitly approved the independent execution on 2026-12-23.
The actual approval reference, reviewer, authorization date and clean
harness commit were recorded in `dist/p0-020/approval-v1.json` before
generation. The original blank authorization format is preserved below
for provenance. The approval and evidence hashes are recorded in the
[completed report](omnia-independent-result.md#run-record).

```json
{
  "run_id": "independent-v1",
  "configuration_sha256": "2ac3a6307e9db20ba6d5b9155d0845f194cfeac25d2635cb1ef593e1e0cc3dca",
  "inventory_sha256": "371fbf061565d834e5e28d5444d02a78f17d6bba8d7aa5418bfd0a999ec4b7dc",
  "template_sha256": "e9c1f457ac7fefb3dac4f8dda277e52cc791847a6d72b8be36d0dcfcf13a8b76",
  "approved_at_utc": "",
  "reviewer": "",
  "approval_reference": "",
  "harness_revision": ""
}
```

The authorized command from the repository root is fixed to the reserved
split and a new `independent-v1` directory. Keep stdout and stderr in the
run log alongside the directory.

```sh
env -u PYTHONPATH PYTHONNOUSERSITE=1 PYTHONHASHSEED=0 \
  OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 OMP_NUM_THREADS=1 \
  dist/p0-020/env/bin/python -B -m benchmarks.omnia_run \
  --independent --candidate dist/p0-020 \
  --authorization dist/p0-020/approval-v1.json \
  dist/p0-020/independent-v1 > dist/p0-020/independent-v1.log 2>&1
```

The exact command above ran once under harness revision
`354ec3cfd97dc5121acec172ebdffdacb026e489`, beginning at 10:43:18 UTC
on 2026-12-23. The run completed with an exit code of zero. The approval,
generated report, source overlap check and run record are preserved and
reviewed in the [independent result](omnia-independent-result.md).
The four missed reference starts remain in that report. The frozen blank
template remains archived and the independent data and results are sealed.
