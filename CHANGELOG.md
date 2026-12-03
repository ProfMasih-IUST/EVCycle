# Changelog

## 1.1.0 (2026-12-03)

First public release, published at <https://github.com/ProfMasih-IUST/EVCycle> under the MIT license.

- Reconstruct OpenRouteService elevation stations from cumulative geometry spacing and use the documented HeiGIT API hostname.
- Record provider/effective target durations, emitted duration, target/integrated distances, signed distance residuals, configurable tolerances, and synthetic-fixture provenance in frame metadata.
- Add strict distance rejection while retaining warning-only behavior by default; strict mode does not attempt to repair cap-limited profiles.
- Introduce `inverse_duration_scale` as the canonical API/CLI control and deprecate the Python `traffic_multiplier` alias.
- Label offline mock output as synthetic in CLI output and exported metadata.
- Define energy output units, reject per-distance metrics for nonpositive distance, and document the non-regenerative proxy limitations.
- Ship an authorized MIT `LICENSE`, `CITATION.cff` release metadata, and a `.gitignore`; no archive DOI is asserted.
- Do not add measured-data validation or claim empirical calibration.
