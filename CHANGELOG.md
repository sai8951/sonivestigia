# Changelog

## 0.2.0

### Omnia

- Add `sonivestigia.omnia` for acoustic analysis of single-channel mixtures.
- Provide batch and bounded-history streaming analysis with selectable
  level, eight-band power and shares, spectral centroid, flatness,
  spectral change, positive level rise, attack score and attack frame indices.
- Share Core's resampling and 22,050 Hz analysis clock with Mono. Omnia
  uses a 256-sample hop, a 1,024-sample spectral window and a 512-sample
  attack window. Stream output uses absolute frame indices with a final flush.
- Include [API documentation](docs/omnia-api.md) and an
  [example](examples/omnia.py) for native Python and Pyodide.

### Compatibility and validation

- Existing Core and Mono package files, public imports and behavior are
  unchanged from 0.1.0. Python ≥3.10 and NumPy ≥1.23 remain the requirements.
- Upgrade and clean-install rehearsals passed on Python 3.10 / NumPy 1.23.0
  and Python 3.13 / NumPy 2.5.5. The installed wheel was verified in Pyodide.
- The [independent synthetic attack evaluation](docs/omnia-independent-result.md)
  passed all frozen gates: pooled F1 0.999794, 9,716 of 9,720 starts matched,
  median absolute timing error 3.628118 ms, and zero detections over 40 minutes
  of the specified negative controls. Four noise-burst starts were missed.
- A separate [exploratory review of 25 real recordings](docs/omnia-validation.md#exploratory-review-of-25-recordings)
  characterized interpretation limits and batch/stream agreement. Human
  onset annotation and listener agreement remain future research. The
  accuracy figures above apply to the evaluated synthetic conditions.

### Scope

Omnia reports signal measurements and relative rises. Low-frequency power
fluctuations, beating, startup effects and closely spaced sounds can affect
attacks. Source separation, perceived events, offsets and additional
descriptors are outside this release's measurement contract.

## 0.1.0

- Initial Core and Mono release. See the
  [0.1.0 release notes](docs/0.1.0.md) and
  [validation results](docs/validation-0.1.0.md).
