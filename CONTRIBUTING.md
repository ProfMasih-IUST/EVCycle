# Contributing

1. Install the package and development dependencies: `python -m pip install -e ".[dev]"`.
2. Run the offline test suite with `pytest -q`.
3. Run `python examples/offline_example.py` and inspect the CSV and metadata sidecar.
4. Keep synthetic fixtures separate from empirical data and never describe regression tests as validation against driving observations.
5. Do not add benchmark comparisons based on hand-set summary targets. Any empirical evaluation must identify the measured data, preprocessing, route matching, and evaluation protocol.
6. Update `CHANGELOG.md` and, where applicable, the manuscript after changes are reviewed.
7. Open an issue at <https://github.com/ProfMasih-IUST/EVCycle/issues> to report bugs or propose changes.
