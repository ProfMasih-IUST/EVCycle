from datetime import time

import numpy as np

from evcycle.models import RouteInput
from evcycle.routers import MockRouter
from evcycle.routers.online import _geometry_distance_stations


def test_mock_router_is_deterministic():
    request = RouteInput(
        origin=(39.9042, 116.4074),
        destination=(39.9592, 116.4584),
        departure_time=time(8, 0),
        day_of_week=1,
        month=1,
    )
    first = MockRouter().route(request)
    second = MockRouter().route(request)
    assert first.distance_m == second.distance_m
    assert first.duration_s == second.duration_s
    assert np.allclose(first.elevation_samples_m, second.elevation_samples_m)


def test_geometry_stations_follow_uneven_vertex_spacing():
    coordinates = [[0.0, 0.0, 10.0], [0.01, 0.0, 20.0], [0.03, 0.0, 30.0]]
    stations = _geometry_distance_stations(coordinates, 9000.0)

    assert stations[0] == 0.0
    assert stations[-1] == 9000.0
    assert np.isclose(stations[1] / stations[-1], 1.0 / 3.0, atol=1e-4)
