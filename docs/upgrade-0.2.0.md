# Sonivestigia 0.2.0 upgrade and clean-install rehearsal

[← Release checklist](release-0.2.0.md#p1-upgrade-rehearsal) · [Native candidate](release-0.2.0.md#native-evaluation-candidate) · [Independent evaluation](omnia-independent-result.md)

**2026-12-23 UTC — pass** on Apple M4 Pro, macOS 27.2.1 arm64. The
published 0.1.0 was upgraded in place to the exact frozen 0.2.0 wheel
on both the minimum supported and current native numerical environments.
Separate clean 0.2.0 installations and a Pyodide wheel installation passed.
Only development fixtures were used. The archived independent population
was excluded from all compatibility and runtime checks.

## Artifact identity

Downloaded the actual published 0.1.0 universal wheel and public release
metadata from [PyPI](https://pypi.org/project/sonivestigia/0.1.0/) and
[its version-specific JSON](https://pypi.org/pypi/sonivestigia/0.1.0/json).
The downloaded wheel's SHA-256 matched the registry metadata and the
previously approved 0.1.0 preparation artifact. All nine Python members
were byte-identical to both the earlier local 0.1.0 wheel and the frozen
0.2.0 candidate. All members of the earlier local and published 0.1.0 wheels
matched after extraction, despite their different archive digests.

| Artifact | SHA-256 |
| --- | --- |
| Published `sonivestigia-0.1.0-py3-none-any.whl` | `9dd42a02cf8a4e59559bb72e9d2ca7fea3115345073e0bba244194b67ec524fb` |
| Retrieved PyPI version metadata | `86bdd78badd6647b5e3dee99845c8c8e7dc394531566dfce110a3ff05ef9130f` |
| Frozen `sonivestigia-0.2.0-py3-none-any.whl` | `ae31c59c7a652fff7acfc5429fac6897b5fc5a3001d3af627ee0295567ff8daf` |

The published wheel was uploaded on 2026-12-21 11:54:55 UTC. This rehearsal
installed that downloaded file. The 0.2.0 wheel is the candidate at
`43b20e115b41a9822d1c59888b3faff8241d284f` used for independent evaluation.
Its source and algorithm remain unchanged.

## Native verification

Created four empty virtual environments in a temporary directory outside
the repository, using the existing conda-forge base interpreters with
system site-packages disabled. Exported tests and examples from tag
`v0.1.0` and the reviewed branch at `5e5e22b70beb8061fbf0c3921388537d65e4176d`
to the same external directory without exporting `src`. Invoked each
Python process with isolated imports (`-I`) and inspected its package
paths. The minimum NumPy wheel came from PyPI; the current NumPy wheel
came from the frozen candidate's retained dependency wheels.

For each pair, first installed published 0.1.0 with the selected NumPy
version and ran `pip check`, package-member verification, the original
Mono example, the legacy tests and the compatibility fixture. Then used
pip to upgrade in place to the frozen wheel while constraining NumPy to
the same version. Restarted Python and repeated version, import, dependency,
example and fixture checks, and the full current suite. Separately created
a clean environment and installed only the frozen wheel with its NumPy
dependency, verified the installation, then added pytest to run the same
tests. In both pairs, the package freeze differed across the upgrade
only in Sonivestigia's wheel reference/version; the upgraded and fresh
environment freezes matched after test dependencies were installed.

| Environment | Published 0.1.0 tests | In-place upgrade to 0.2.0 | Clean 0.2.0 install | Dependency checks |
| --- | ---: | ---: | ---: | --- |
| Minimum: CPython 3.10.20 / NumPy 1.23.0 | 91/91 | 153/153 | 153/153 | All passed |
| Current: CPython 3.13.18 / NumPy 2.5.5 | 91/91 | 153/153 | 153/153 | All passed |

The minimum venv used pip 23.0.1, pytest 9.2.0, and the current venv used
pip 26.2.2, pytest 9.2.0. The Python and NumPy versions stayed fixed on
each upgrade. The current pair matches the core numerical environment
of the native evaluation candidate. Package import paths in all six
installation states resolved inside the respective virtual environments.
For each state, all installed Python members matched the source wheel
byte-for-byte (nine for 0.1.0 and eleven for 0.2.0).

### Core and Mono compatibility fixture

Use the existing four-second float32 PCM from the release review, generated
at each input rate with one second each of a 220 Hz tone of amplitude .2,
zeros, a 330 Hz tone of amplitude .14, and Gaussian noise with SD .02 from
`np.random.default_rng(7)`. Compare 22,050, 44,100 and 48,000 Hz with push
sizes 479 and 8,192 and both whisper settings (12 cases per installation).

The compatibility probe serialized Core/Mono exports, callable signatures,
resampled PCM, batch features and events, cleaned pitch and unpitched
masks, debug Analyzer results and raw callbacks, EventStream features,
contours and event callbacks in emitted order, and stream state. Array
records contain dtype, shape and SHA-256 of the data bytes, with scalar
values preserved. It also asserted contiguous callback coverage, contour
delivery before the closing event callback, and empty retained frames
after finish. Each installation produced 180 ordered EventStream callback
records across the 12 cases.

| Native environment | Compatibility record SHA-256, identical for all three installation states |
| --- | --- |
| Python 3.10.20, NumPy 1.23.0 | `ab00871a77b7469a69b0cf9a78b6dbc2a3791b637b07ed373c4be86432b8d038` |
| Python 3.13.18, NumPy 2.5.5 | `3ba0b5d5ac6f9c23898877cd8c5bca220644305201968bfc8dd6841dc39ab94a` |

All compatibility records were byte-identical within the same Python and
NumPy pair before upgrade, after upgrade, and after fresh installation.
The unchanged Mono example printed identical output in all six states,
including median F0 220.00945 Hz and the same event and callback output.
This is a within-environment byte comparison; the two environments have
distinct fixture/output record digests.

### Omnia after upgrade and clean installation

All four 0.2.0 native installations passed public import and callback
verification using the documented 48 kHz, 1 s signal with a seed-7 noise
burst beginning at .250 s. With 479-sample pushes, streaming and batch
all-output arrays matched exactly, including attack indices, timestamps
and NaN masks. Each returned 87 frames in 86 callbacks with an attack at
frame 21 (0.243809524 s). The two examples ran in all four environments.
The Omnia example reported the same centroid (4,886 Hz), band shares,
and attack times (0.255 s and 0.755 s).

## Wheel installation in Pyodide

Node 24.24.0, Pyodide 0.28.3, CPython 3.13.2, NumPy 2.2.5, from the
local Sonus Pictus runtime. Created a fresh runtime, loaded its local
NumPy wheel, verified the candidate SHA-256 and installed the frozen
0.2.0 wheel using `py.loadPackage` on the local wheel. All 11 installed
Python members matched the wheel and the package resolved from the
runtime's `site-packages`. Metadata reported 0.2.0. Core, Mono and Omnia
imports, the same Omnia callback fixture, and both unchanged examples
passed. Omnia returned 87 frames, 86 callbacks and frame 21 at
0.243809524 s; within-runtime batch/stream arrays matched exactly.
The examples printed the same results as native. This installed-wheel
check supplements the previously measured stream parity evidence. The
full P1 final artifact and performance review remains outstanding.

## Recorded procedure and evidence

The local rehearsal evidence includes downloaded registry metadata and
wheels, the two Python probes, native execution script, six installed
identity records (including import paths and dependency versions),
complete fixture records, install/upgrade logs, `pip check` results,
package freezes, test logs, examples and the Pyodide script/log.
The evidence inventory covers 69 files. The local management location is
maintained outside Git; private absolute import paths are kept in the
original records. Representative evidence digests follow.

| Evidence | SHA-256 |
| --- | --- |
| Full evidence checksum inventory | `a7119d28b72cfb7e16caf509c63c52c1da159fa92b2f0ffec4ce86983334556c` |
| Mono compatibility probe | `002dae1b73e2df07750f75fb2d244b47516e77ed2c68b908c9b546707d90eeab` |
| Installed-wheel identity and Omnia probe | `cac61637e0c89181662cd8aa75e4ed1be69a95b491839dd6ed567dc89e308472` |
| Native rehearsal script | `955bdb256314847be4848f569f40a0cdd90f1597d0c998602556b7650afa816e` |
| Minimum 0.1.0 test log | `cc10bd6b28e4f3f10682ad49c55df6487c599ee0503adc501f1f9724688093fe` |
| Minimum upgraded 0.2.0 test log | `b5604b354968c9611f9156326c5e0a54698c59b13e9a61d8e25cddf855a7fb97` |
| Minimum fresh 0.2.0 test log | `9b396de2c58b5cc14205144f7422d2a0cbe6cd940a1ecdd014e8948368e10eef` |
| Current 0.1.0 test log | `45e4f694d994e4dfd2c29d10f699ab5b26b0138cc63a2a3a9522c617afdba342` |
| Current upgraded 0.2.0 test log | `ed0708815270fe74b998a89237d9c0bd0c0607a63b8f12abc4530812010c1ae3` |
| Current fresh 0.2.0 test log | `abc6f2d2b393df30d077289d394718b7024494065a90527282f8e03bc161060c` |
| Mono example output (all installations) | `ac279ddc1a0e38547834fa3d4efb024dc15bc1717b98a3584031d130e66b8d77` |
| Omnia example output (all 0.2.0 native installations) | `d4167b3e045088c8b3fa072aa78fcea332599e521c3b39d66a60610806acc5bb` |
| Pyodide wheel script | `db3eb6bf76ba024188541eae63a6ce69cb6df050316de10b35314ca0bfad2640` |
| Pyodide wheel log | `8681f9072e63d4dfb536d69cd8ac79d42d678f3c505468848684813663053cbc` |

The native procedure used offline pip installation from the verified
wheel/dependency directories with the NumPy constraint, followed by
`pip check`, fresh Python invocations, and isolated tests using
`python -I -B -m pytest -q -c /dev/null <exported-tests>`. To repeat the
upgrade, use the recorded fixture and toolchain, verify both wheel
digests, keep Python and NumPy fixed, create fresh venvs and compare
the fixture records before and after the upgrade and fresh install.
The existing independent evaluation data remain reserved for research
evidence only.
