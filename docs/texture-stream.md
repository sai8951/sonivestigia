# Streaming Texture on a shared frame clock

[← Research plan](texture.md#3-verify-streaming-and-compatibility) ·
[Window comparison](texture-windows.md) · [README](../README.md#documentation)

**Development decision.** Keep the 512-sample attack path and the
1,024-sample spectral path as the leading candidate for 0.2.0.
A short-window level rise can be confirmed when the corresponding long
spectrum becomes available. At small block sizes this saves one hop of
waiting for a joint callback. The [benchmark](../benchmarks/texture_stream.py)
is a prototype. No public API or detector parameters are frozen.

## Alignment and availability

Resample once with Core to 22,050 Hz. Frame i has center c = 256i samples
and timestamp c / 22050 seconds in both paths. Intervals exclude the right
endpoint. Both paths use periodic Hann windows and edge zero padding.

| Quantity for frame i | Samples used | Last required boundary |
| --- | --- | --- |
| Short level | [c−256, c+256) | c+256 |
| Next short level for peak confirmation | [c, c+512) | c+512 |
| Spectrum | [c−512, c+512) | c+512 |
| Next long level for single-window confirmation | [c−256, c+768) | c+768 |

The dual path computes short energy directly as a weighted mean square.
The single path reuses the long FFT power sum. Both use the same 43-hop
median and MAD, threshold 5, one future score and four-hop suppression.
The prior short lookahead becomes the next current score. The single path
holds one row. Both emit a contiguous frame range and absolute attack
indices together. At end of input the last real frame gets a zero right
score. No additional padded frame is emitted.

Thus the algorithmic waits are 23.22 and 34.83 ms respectively.
A feature-only single-window callback could also arrive after 23.22 ms
if attack confirmation were delivered separately. Peak timestamps can
differ between detectors because they use different evidence. Timestamps
denote frame centers, independently of callback arrival or true onset.

## Numerical checks

Only development fixtures were generated. The independent evaluation seeds
100–119 remain unused. Ten boundary cases from 1 to 1,025 samples end in
an impulse. Three longer clips at 22,050, 44,100 and 48,000 Hz combine
silence, integer-derived noise (seed 7), isolated impulses and a partial
final hop. The final 37 input samples extend beyond two seconds.

For each of 13 clips and both modes, run eight external partitions per
runtime (208 runs each). Feed one entire clip, individual samples, fixed
255, 256, 257 and 4,096 samples, seeded random steps of 1–2,499, and splits
around marked impulses. Internally cap each input slice at 4,096.
Check contiguous callback ranges, hit ownership, final count and the
precise ready-frame count after every push at 22,050 Hz. The batch oracle
uses the original FFT-based window experiment for both attack lengths,
independent band reductions and the same Core resampler.

| Check | Observed |
| --- | --- |
| Each partition vs whole-input stream, within runtime | Exact array equality including NaN positions and identical hits |
| Native streaming vs batch, maximum absolute difference | 1.82e−12 |
| Pyodide streaming vs batch, maximum absolute difference | 2.73e−12 |
| Native vs Pyodide stream, maximum absolute difference | 2.73e−12 |
| Cross-runtime frame counts, invalid-value masks and hit indices | All equal |
| Single vs dual 1,024-window descriptors | All within tolerance |

Compare all 22 columns (level, eight band powers, eight shares, centroid,
flatness, spectral change, rise and score) at relative tolerance 1e−5 and
absolute tolerance 1e−7. Maxima span different units. For example the
48 kHz clip produced 173 frames in both runtimes. The dual detector marked
frames 7, 43, 86 and 172. The single detector marked 6, 42, 85 and 172.
Each mode reproduced its own batch decisions through the final frame.

## Performance protocol

Apple M4 Pro, native Python 3.13.18 / NumPy 2.5.5 and Node 24.24.0 with
Pyodide 0.28.3 / Python 3.13.2 / NumPy 2.2.5. Each process warms up on
three passes of a 128-block noise loop with impulses (seed 7), then starts
a fresh analyzer. Repeat the loop without storing the stream. A discarding
callback counts frames and hits and updates fixed-size histograms.
All elapsed times include that instrumentation and exclude runtime startup.

Delay is simulated audio time from frame center to the end of the input
block that releases it, plus measured time from push entry to callback.
The final flush is timed from finish entry. Report p95 across frames in
0.01 ms bins. Work p95 samples callback-bearing calls only, in microseconds.
The 48 kHz case includes Core's resampling and 16-sample right context
(0.33 ms). Block arrival quantizes the resulting delay. This accelerated
replay excludes device buffers, scheduling jitter and browser UI work.

### Incremental cost and delivery

Medians across three fresh processes per mode and runtime. Compare elapsed
time for equal input durations. The 2,048-sample runs used ten minutes,
the others one minute. Each pair is single → dual. Speed divides audio
duration by elapsed time. The cost column uses the unrounded elapsed times.

| Runtime | Input Hz / block | Wall seconds | Added cost | Dual speed | Frame delay p95 ms | Callback work p95 µs |
| --- | --- | --- | ---: | ---: | --- | --- |
| Native | 22050 / 256 | .3546 → .3911 | 10.3% | 153× | 34.90 → 23.30 | 77 → 82 |
| Pyodide | 22050 / 256 | .7312 → .8042 | 10.0% | 75× | 34.98 → 23.38 | 152 → 165 |
| Native | 48000 / 480 | .4838 → .5280 | 9.1% | 114× | 44.70 → 33.09 | 99 → 111 |
| Pyodide | 48000 / 480 | .9971 → 1.0931 | 9.6% | 55× | 44.79 → 33.19 | 200 → 224 |
| Native | 22050 / 2048 | .7261 → .7845 | 8.0% | 765× | 116.20 → 104.60 | 124 → 133 |
| Pyodide | 22050 / 2048 | 1.3804 → 1.5026 | 8.9% | 399× | 116.30 → 104.71 | 223 → 244 |

The short path needs no second FFT. The measured incremental cost includes
buffer handling and both detectors' different pending state. At 256 samples
the dual path reaches a joint callback close to its theoretical 23.22 ms
minimum. At 2,048 samples, waiting for input dominates. Prefer small blocks
for interactive use and reserve large blocks for throughput. The loop
length varies with block size, so compare modes within rows.

### One-hour replay

One fresh process per row, 22,050 Hz and 2,048 samples per push. Columns
with three readings show cumulative checkpoints at 1, 10 and 60 minutes.
Intermediate readings occur after the first block reaching the checkpoint.
Only the last reading includes the final partial block and flush.

| Runtime and path | Peak process RSS MiB | Speed × real time | p95 delay ms | Total wall seconds |
| --- | --- | --- | --- | ---: |
| Native single | 39.47 / 42.14 / 44.59 | 788 / 814 / 831 | 116.21 / 116.21 / 116.20 | 4.331 |
| Native dual | 37.89 / 40.59 / 43.22 | 735 / 745 / 752 | 104.61 / 104.61 / 104.60 | 4.789 |
| Pyodide single | 243.45 / 244.16 / 244.31 | 394 / 432 / 444 | 116.31 / 116.30 / 116.30 | 8.115 |
| Pyodide dual | 236.45 / 237.20 / 237.31 | 364 / 397 / 406 | 104.72 / 104.71 / 104.70 | 8.868 |

Each run returned 310,079 frames and 7,267 peaks. The loop is a load
test without accuracy labels. Process peaks include runtime and allocator
overhead. Native dual peak RSS grew 5.33 MiB from minute 1 to 60, while
Node dual grew 0.86 MiB. WebAssembly heap capacity stayed at 41.56 MiB.
Separate process baselines vary. These figures do not establish a memory
saving for either mode or rule out slow allocator growth.

The largest retained audio tail was 800 samples in these runs. The code
checks the tail is below 1,024 and keeps at most 43 past rises, one
previous normalized spectrum and one pending decision. No output history
is retained in the load test. Memory for callback results saved by a client
would be additional. The hour-long test ran faster than playback and does
not cover an hour of browser scheduling or thermal behavior.

## Mono and scope

No changes to package source or tests relative to v0.1.0. All 91 existing
native tests passed. The existing accuracy benchmark passed under both
runtimes, including Mono tone, whisper, silence, event and contour checks.
The new path runs only in benchmarks. Concurrent Mono plus Texture load,
live microphone delivery and listening evaluation remain open.

## Reproduce

Run from the repository root. The Node harness expects the existing sibling
Vox Picta Pyodide runtime. Verification writes the numerical payloads to
local ignored files. Run without Python optimization so assertions execute.

```sh
export PYTHONPATH=src
mkdir -p results
python benchmarks/texture_stream.py verify > results/ts-native
node benchmarks/wasm.mjs sonivestigia texture_stream verify > results/ts-wasm
python benchmarks/texture_stream.py compare results/ts-native results/ts-wasm
python -m pytest -q
python benchmarks/accuracy.py sonivestigia
node benchmarks/wasm.mjs sonivestigia accuracy
```

For speed, arguments are mode, input block samples, audio minutes and
input rate. Repeat for single and dual. Use 2048 60 22050 once and
2048 10 22050, 256 1 22050 and 480 1 48000 three times each.

```sh
python benchmarks/texture_stream.py dual 2048 60 22050
node benchmarks/wasm.mjs sonivestigia texture_stream dual 2048 60 22050
```
