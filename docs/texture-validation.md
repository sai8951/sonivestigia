# Texture implementation checks for 0.2.0

[← Texture API](texture-api.md) · [Research plan](texture.md) · [README](../README.md#documentation)

The implementation reproduces the 512-sample detector and 1,024-sample
descriptors on the development inputs. Keep this pair for the next
evaluation. No held-out seeds (100–119), independent recordings or
listening ratings were used. All thresholds remain development choices.

## What shipped on this branch

The NumPy implementation exposes batch and synchronous streaming analysis
with selectable frame measurements and sparse attack indices. The two
paths share one resampled signal and a 256-sample hop. The public stream
returns named arrays and absolute indices. Attack-only analysis computes
weighted short-window power directly. Spectral-only analysis skips the
short-window detector. The modules share only Core infrastructure with
Mono. No rendering or source classification is involved.

## Acoustic and numerical validation

The [development grid](texture-windows.md) contains 780 clips across
22,050, 44,100 and 48,000 Hz, with seeds 0–19. Compare the public batch
result for every clip against an independent window calculation using
FFT power for both lengths and the original batch peak picker. Native
Python reproduced all attack indices and all 22 dense columns within
relative tolerance 1e−5 and absolute tolerance 1e−7 including NaN masks.
Both implementations use the same Core resampler.

| Measurement | 512 experiment | Public API |
| --- | ---: | ---: |
| Precision / recall | .9994 / .9998 | .9994 / .9998 |
| F1 over 9,720 reference attacks | .9996 | .9996 |
| Median signed error (ms) | −1.00 | −1.00 |
| Median / p95 absolute error (ms) | 3.76 / 9.85 | 3.76 / 9.85 |
| False alarms per minute of controls | .05 | .05 |

The result demonstrates reproduction of a tuned synthetic experiment.
Real sounds can change at nearly constant level. For those transitions
inspect spectral change or band shares even when the detector is quiet.

The [streaming protocol](texture-stream.md#numerical-checks) ran on
13 additional boundary and development fixtures with eight partitions
per runtime (104 public streams each). Batch and streaming arrays agreed
exactly within each runtime, including peak indices and silence masks.
Comparing native to Pyodide, maximum absolute difference across all
columns was 2.73e−12 and frame counts and peak lists agreed exactly.
The last partial hop was flushed. The detector and spectrum both assign
frame i to 256i / 22050 seconds.

## Cost and latency

Apple M4 Pro, native Python 3.13.18 / NumPy 2.5.5 and Node 24.24.0
with Pyodide 0.28.3 / Python 3.13.2 / NumPy 2.2.5. Measurements use
the [same replay procedure](texture-stream.md#performance-protocol)
with all public outputs enabled. Each cell compares one warmed run per
mode. Small differences can reflect machine load. The single and dual
references are the benchmark prototypes. The public path includes
validation, callback delivery and a retained-state check.

| Runtime | Input Hz / samples | Audio | Single seconds | Dual prototype seconds | Public seconds | Public speed | Public p95 delay ms |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |
| Native | 22050 / 256 | 1 min | .370 | .379 | .383 | 157× | 23.30 |
| Pyodide | 22050 / 256 | 1 min | .780 | .807 | .802 | 75× | 23.39 |
| Native | 48000 / 480 | 1 min | .503 | .510 | .512 | 117× | 33.09 |
| Pyodide | 48000 / 480 | 1 min | 1.048 | 1.070 | 1.054 | 57× | 33.19 |
| Native | 22050 / 2048 | 60 min | 4.287 | 4.488 | 4.464 | 807× | 104.60 |
| Pyodide | 22050 / 2048 | 60 min | 8.154 | 8.665 | 8.893 | 405× | 104.70 |

At 48 kHz / 480, single-window p95 was 44.70 ms native and 44.80 ms
under Pyodide. One future short score fits in the current long window,
saving one hop for joint delivery. The largest measured wall-time increase
over the dual prototype was about 2.6% and over the single prototype about
9.1%. Large input blocks improve throughput while adding buffering delay.
Delays model audio arrival plus measured processing, excluding microphone,
device and browser scheduling.

The hour replay returned 310,079 frames and 7,267 attacks in both runtimes.
At 1, 10 and 60 minutes, peak process RSS was 38.97 / 41.08 / 44.80 MiB
native and 238.84 / 238.88 / 239.05 MiB in Node. WebAssembly heap capacity
stayed at 41.56 MiB. Retained PCM stayed below 1,024 samples and history
at or below 43 rises. Peak RSS includes allocator and runtime overhead.
The native increase merits monitoring. The test discards output and does
not measure prolonged live capture or a client that stores every batch.

## Tests and compatibility

Thirty Texture tests cover power conservation, known frequencies, noise,
silence, gain, timing, selection, branch skipping, input errors, stream
lifetime and development regressions. Separately, 91 existing tests and
the Mono accuracy checks on native Python and Pyodide passed. Mono and
Core sources match v0.1.0. Those checks establish backward compatibility
on the tested inputs only. Texture quality is evaluated above.

## Reproduction

Run from the repository root with the test dependencies installed. The
Node commands use the sibling Pyodide runtime described in the streaming
protocol. Verification files contain the numerical arrays for comparison.

```sh
export PYTHONPATH=src
mkdir -p results
python -m pytest -q
python examples/texture.py
python benchmarks/texture_stream.py development
python benchmarks/texture_stream.py public verify > results/texture-native
node benchmarks/wasm.mjs sonivestigia texture_stream public verify > results/texture-wasm
python benchmarks/texture_stream.py compare results/texture-native results/texture-wasm
python benchmarks/accuracy.py sonivestigia
node benchmarks/wasm.mjs sonivestigia accuracy
```

For each mode (public, dual, single), run both commands below with
2048 60 22050, 256 1 22050 and 480 1 48000 (block, minutes, input Hz).

```sh
python benchmarks/texture_stream.py public 2048 60 22050
node benchmarks/wasm.mjs sonivestigia texture_stream public 2048 60 22050
```
