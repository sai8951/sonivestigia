# 0.1.0 candidate validation

[← Back to README · Documentation](https://github.com/sai8951/sonivestigia/blob/main/README.md#documentation)

Measured on Apple Silicon, macOS, with the frozen library source from
`7a21f8a`. Native Python 3.13.18 used NumPy 2.5.5. Node 24.24.0 hosted
Pyodide 0.28.3, Python 3.13.2 and NumPy 2.2.5. Each cell is a single
fresh-process run. See [commands and definitions](phase1.md#profiles).
Keep raw logs, inputs and machine-specific outputs outside Git.

## EventStream

48 kHz synthetic 220 Hz tone, whisper enabled, all three callbacks, no
retained results, 8192-sample pushes. Pauses are 1/3 s every 10 s.
Elapsed seconds exclude runtime launch. Each pair is continuous / pauses.

| Input minutes | Native seconds | Pyodide seconds |
| ---: | ---: | ---: |
| 5 | 1.147 / 1.122 | 1.854 / 1.884 |
| 15 | 3.378 / 3.405 | 5.570 / 5.590 |
| 30 | 7.060 / 6.862 | 10.971 / 11.044 |
| 60 | 13.824 / 13.802 | 22.205 / 22.466 |

| 60 minute profile | RTF | Peak process RSS (MiB) | Final push through finish (ms) |
| --- | ---: | ---: | ---: |
| Native continuous | 0.003840 | 79.5 | 1.74 |
| Native pauses | 0.003834 | 78.6 | 1.27 |
| Pyodide continuous | 0.006168 | 240.3 | 3.02 |
| Pyodide pauses | 0.006241 | 244.5 | 2.37 |

All 16 runs peaked at 224 buffered frames after pushes and drained to zero.
All eight Pyodide runs ended with 52,297,728 bytes of linear memory capacity.
RSS includes the host, inputs and allocator. It does not isolate live arrays.
At 60 minutes one sustained event closed at finish. With pauses, 359 of
360 events closed before the last push. No drawing or capture device was timed.

## Analyzer and accuracy

With 10 ms pushes the 60 minute Analyzer took 18.43 s native and 31.06 s
under Pyodide. The historical Vox Picta baseline took 18.00 and 30.29 s.
These single runs cannot establish a statistically significant regression.
Push p99 was 1.08 / 1.50 ms. Module import took 3.32 / 31.03 ms after
NumPy. Local Pyodide startup including NumPy took 807 ms. The imported
analysis source totaled 33,655 bytes (10,462 gzip). Network time is excluded.
The five minute capture simulation emitted 99.94% of frames before stop
with zero simulated queue delay and 0.75 / 1.26 ms remaining at stop.

For 110, 220 and 440 Hz tones at 22050 and 48000 Hz with whisper on and
off, median absolute pitch error was 0.0744 cents and maximum 0.3534 cents
in both runtimes. RMS MAE stayed below 0.000842. Repeated and repartitioned
PCM checks passed. These are controlled tones, not singing accuracy estimates.

For two private recordings, offline and streaming event counts agreed with
whisper enabled (225 and 149) and disabled (244 and 148). No extra splits or
unpitched mask discrepancies were observed at the tested seams. Neither
recording had an unpitched seam, so the dedicated synthetic transition and
128 alignment tests remain necessary. [Device trial scope](phase1.md#application-trial).
