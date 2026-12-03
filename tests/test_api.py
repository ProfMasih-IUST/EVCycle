import numpy as np
import pytest

from evcycle import __version__, generate_cycle


def _cycle(seed=42, **overrides):
    parameters = {
        "lat_start": 39.9042,
        "lon_start": 116.4074,
        "lat_end": 39.9592,
        "lon_end": 116.4584,
        "departure_time": "08:00",
        "day_of_week": "monday",
        "month": 1,
        "router": "mock",
        "seed": seed,
    }
    parameters.update(overrides)
    return generate_cycle(**parameters)


def test_package_version_matches_release():
    assert __version__ == "1.1.0"


def test_offline_cycle_schema_and_bounds():
    frame = _cycle()
    assert list(frame.columns) == [
        "time_s",
        "speed_ms",
        "speed_kmh",
        "elevation_m",
        "acceleration_ms2",
        "road_grade_pct",
        "distance_m",
    ]
    assert len(frame) > 60
    assert np.allclose(np.diff(frame["time_s"]), 1.0)
    assert (frame["speed_ms"] >= 0).all()
    assert frame["speed_kmh"].max() <= 120.0 + 1e-6
    assert frame["distance_m"].is_monotonic_increasing
    assert frame.attrs["synthetic_fixture"] is True
    assert frame.attrs["emitted_duration_s"] == frame["time_s"].iloc[-1]


def test_cycle_is_deterministic_for_fixed_seed():
    first = _cycle(seed=7)
    second = _cycle(seed=7)
    assert np.allclose(first["speed_ms"], second["speed_ms"])
    assert np.allclose(first["elevation_m"], second["elevation_m"])


def test_inverse_duration_scale_is_recorded_and_warns_when_infeasible():
    with pytest.warns(RuntimeWarning, match="integrated distance differs"):
        frame = _cycle(inverse_duration_scale=2.0)
    assert frame.attrs["inverse_duration_scale"] == 2.0
    assert frame.attrs["effective_duration_s"] == frame.attrs["provider_duration_s"] / 2.0


def test_legacy_traffic_multiplier_alias_warns():
    with pytest.warns(DeprecationWarning, match="use inverse_duration_scale"):
        frame = _cycle(traffic_multiplier=1.0)
    assert frame.attrs["inverse_duration_scale"] == 1.0
    assert frame.attrs["traffic_multiplier"] == 1.0


def test_duration_aliases_cannot_be_combined():
    with pytest.raises(ValueError, match="not both"):
        _cycle(inverse_duration_scale=1.0, traffic_multiplier=1.0)


def test_strict_distance_mode_rejects_unreconciled_cycle():
    with pytest.raises(ValueError, match="strict distance check failed"):
        _cycle(inverse_duration_scale=2.0, strict_distance=True)


def test_month_is_accepted_but_does_not_change_fixture():
    january = _cycle(month=1)
    december = _cycle(month=12)
    assert np.allclose(january["speed_ms"], december["speed_ms"])
    assert np.allclose(january["elevation_m"], december["elevation_m"])


def test_distance_matches_router_target_within_three_percent():
    frame = _cycle()
    target = frame.attrs["target_distance_m"]
    actual = frame["distance_m"].iloc[-1]
    assert abs(actual - target) / target < 0.03
    assert frame.attrs["integrated_distance_m"] == actual
    assert frame.attrs["distance_error_m"] == actual - target
    assert frame.attrs["provider_duration_s"] > 0
    assert frame.attrs["effective_duration_s"] == frame.attrs["target_duration_s"]



def test_synthetic_fixture_summary_matches_manuscript():
    from evcycle import CycleMetrics

    frame = _cycle()
    metrics = CycleMetrics.from_frame(frame)
    assert len(frame) == 3025
    assert round(frame.attrs["effective_duration_s"], 2) == 3024.43
    assert round(frame.attrs["emitted_duration_s"], 2) == 3024.0
    assert round(frame.attrs["target_distance_m"], 2) == 8854.86
    assert round(frame.attrs["integrated_distance_m"], 2) == 8852.31
    assert round(frame.attrs["distance_error_m"], 2) == -2.55
    assert round(metrics.avg_speed_kmh, 2) == 10.53
    assert round(metrics.avg_moving_speed_kmh, 2) == 23.82
    assert round(metrics.idle_fraction * 100, 2) == 55.77
    assert round(frame["road_grade_pct"].min(), 2) == -3.79
    assert round(frame["road_grade_pct"].max(), 2) == 3.81
    assert round(metrics.energy_proxy_kwh_per_100km, 2) == 32.56


def test_initial_grade_and_acceleration_are_zero():
    frame = _cycle()
    assert frame.loc[0, "road_grade_pct"] == 0.0
    assert frame.loc[0, "acceleration_ms2"] == 0.0
