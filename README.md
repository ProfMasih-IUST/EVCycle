# EVCycle

EVCycle converts an origin--destination request and routing-provider metadata into a one-second speed, elevation, grade, and cumulative-distance record. Its scope is simulation-input preparation and software integration, not observed-driving reconstruction or validated vehicle-energy prediction.

**Evidence boundary:** the default `MockRouter` produces a deterministic synthetic fixture, not road-network, traffic, elevation, or vehicle observations. Online router responses are route metadata, not observed speed histories. No measured GPS or telematics data are included. The energy field is a non-regenerative screening proxy; it must not be presented as validated consumption.

Version 1.1.0 includes the offline mock, OSRM and OpenRouteService adapters, descriptive metrics, CSV/JSON export, and generic Monte Carlo and Sobol--Jansen wrappers. Provider output may change over time, and requests are not cached.

- Repository: <https://github.com/ProfMasih-IUST/EVCycle>
- License: MIT (see `LICENSE`)
- Documentation: `INSTALL.md`, `USAGE.md`, `CHANGELOG.md`, `SOURCE_PROVENANCE.md`
- Citation metadata: `CITATION.cff` (version 1.1.0; no archive DOI asserted)

## Quick start

~~~bash
python -m pip install -e ".[dev]"
pytest -q
~~~

Run the offline example without credentials:

~~~bash
python examples/offline_example.py
~~~

The canonical duration control is `inverse_duration_scale`. `traffic_multiplier` remains available in Python as a deprecated alias. `strict_distance=True` rejects a generated cycle when its distance residual exceeds the configured tolerance; it does not alter stops or relax speed caps to force a match.

See `INSTALL.md` for environment setup, `USAGE.md` for parameter semantics and the online routers, and `SOURCE_PROVENANCE.md` for the implementation's provenance and evidence limits.
