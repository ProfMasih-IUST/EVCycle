import numpy as np

from evcycle.uncertainty import monte_carlo_inputs, sobol_jansen


def test_monte_carlo_ranges_and_seed():
    first = monte_carlo_inputs(n=25, seed=42)
    second = monte_carlo_inputs(n=25, seed=42)
    assert first.equals(second)
    assert first["departure_offset_min"].between(-30, 30).all()
    assert first["elevation_offset_m"].between(-5, 5).all()
    assert first["inverse_duration_scale"].between(0.8, 1.2).all()


def test_sobol_jansen_returns_two_parameters():
    def model(params):
        return 2.0 * params["inverse_duration_scale"] + 0.5 * params["grade_coefficient"]

    result = sobol_jansen(model, n_base=32, seed=42)
    assert list(result["parameter"]) == ["inverse_duration_scale", "grade_coefficient"]
    assert np.isfinite(result[["S1", "ST"]].to_numpy()).all()
    assert result.loc[0, "ST"] > result.loc[1, "ST"]


def test_sobol_jansen_requires_power_of_two_sample_count():
    def model(params):
        return params["inverse_duration_scale"] + params["grade_coefficient"]

    try:
        sobol_jansen(model, n_base=1000, seed=42)
    except ValueError as error:
        assert "power of two" in str(error)
    else:
        raise AssertionError("non-power-of-two Sobol sample count was accepted")


def test_sobol_jansen_uses_four_model_evaluations_per_base_sample():
    evaluations = 0

    def model(params):
        nonlocal evaluations
        evaluations += 1
        return params["inverse_duration_scale"] + params["grade_coefficient"]

    sobol_jansen(model, n_base=16, seed=42)
    assert evaluations == 16 * (2 + 2)
