# Installation

## Requirements

- Python 3.10 or later
- Dependencies declared in `pyproject.toml`
- The MIT license text is provided in `LICENSE`

Create and activate a virtual environment, then install from this directory:

~~~bash
python -m pip install -e ".[dev]"
pytest -q
~~~

All automated tests use local code or mocked HTTP responses. The default test suite does not require live routing access and does not validate generated traces against measured driving.

## Optional online routing

The OpenRouteService adapter requires an API key in `ORS_API_KEY`:

~~~bash
export ORS_API_KEY="replace-with-your-key"
evcycle generate --lat-start 39.90 --lon-start 116.40 --lat-end 39.95 --lon-end 116.45 --router ors
~~~

The OSRM public endpoint is also available through the `osrm` router name. Review the providers' current terms and usage limits before making online requests. No caching layer is included. For reproducible tests, use `MockRouter` instead.
