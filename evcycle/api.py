"""Public Python API."""

from __future__ import annotations

from dataclasses import replace
from datetime import datetime, time
from math import isfinite
import warnings

import pandas as pd

from evcycle.models import RouteInput
from evcycle.routers import get_router
from evcycle.synthesis import synthesize_cycle


_WEEKDAYS = {
    "monday": 1,
    "tuesday": 2,
    "wednesday": 3,
    "thursday": 4,
    "friday": 5,
    "saturday": 6,
    "sunday": 7,
}


def _parse_time(value: str | time) -> time:
    if isinstance(value, time):
        return value
    return datetime.strptime(value, "%H:%M").time()


def _parse_weekday(value: str | int) -> int:
    if isinstance(value, int):
        return value
    try:
        return _WEEKDAYS[value.strip().lower()]
    except KeyError as exc:
        raise ValueError(f"unknown weekday: {value}") from exc


def generate_cycle(
    *,
    lat_start: float,
    lon_start: float,
    lat_end: float,
    lon_end: float,
    departure_time: str | time,
    day_of_week: str | int,
    month: int,
    router: str = "mock",
    seed: int = 42,
    route_id: str = "route",
    inverse_duration_scale: float | None = None,
    traffic_multiplier: float | None = None,
    grade_coefficient: float = 1.0,
    elevation_offset_m: float = 0.0,
    distance_tolerance_m: float = 5.0,
    strict_distance: bool = False,
) -> pd.DataFrame:
    """Generate a one-second cycle; default output is a synthetic fixture.

    ``traffic_multiplier`` is a deprecated alias for
    ``inverse_duration_scale``. ``month`` is required for compatibility but
    currently has no effect on routing or synthesis.
    """
    request = RouteInput(
        origin=(lat_start, lon_start),
        destination=(lat_end, lon_end),
        departure_time=_parse_time(departure_time),
        day_of_week=_parse_weekday(day_of_week),
        month=int(month),
        route_id=route_id,
    )
    if inverse_duration_scale is not None and traffic_multiplier is not None:
        raise ValueError(
            "provide inverse_duration_scale or traffic_multiplier, not both"
        )
    if traffic_multiplier is not None:
        warnings.warn(
            "traffic_multiplier is deprecated; use inverse_duration_scale",
            DeprecationWarning,
            stacklevel=2,
        )
        duration_scale = traffic_multiplier
    else:
        duration_scale = 1.0 if inverse_duration_scale is None else inverse_duration_scale
    if not isfinite(duration_scale) or duration_scale <= 0:
        raise ValueError("inverse_duration_scale must be finite and positive")
    if not isfinite(distance_tolerance_m) or distance_tolerance_m <= 0:
        raise ValueError("distance_tolerance_m must be finite and positive")

    route_data = get_router(router).route(request)
    provider_duration_s = route_data.duration_s
    route_data = replace(
        route_data,
        duration_s=route_data.duration_s / duration_scale,
    )
    cycle = synthesize_cycle(
        route_data,
        request,
        seed=seed,
        time_day_scale=1.0,
        grade_coefficient=grade_coefficient,
        elevation_offset_m=elevation_offset_m,
        distance_tolerance_m=distance_tolerance_m,
    )
    frame = cycle.to_frame()
    integrated_distance_m = float(frame["distance_m"].iloc[-1])
    distance_error_m = integrated_distance_m - route_data.distance_m
    frame.attrs.update(
        {
            "route_id": route_id,
            "router": route_data.provider,
            "seed": seed,
            "target_distance_m": route_data.distance_m,
            "integrated_distance_m": integrated_distance_m,
            "distance_error_m": distance_error_m,
            "provider_duration_s": provider_duration_s,
            "effective_duration_s": route_data.duration_s,
            "target_duration_s": route_data.duration_s,
            "emitted_duration_s": float(frame["time_s"].iloc[-1]),
            "inverse_duration_scale": duration_scale,
            "traffic_multiplier": duration_scale,
            "grade_coefficient": grade_coefficient,
            "elevation_offset_m": elevation_offset_m,
            "distance_tolerance_m": distance_tolerance_m,
            "strict_distance": strict_distance,
            "synthetic_fixture": route_data.provider.lower() == "mockrouter",
        }
    )
    if abs(distance_error_m) > distance_tolerance_m:
        message = (
            f"integrated distance differs from the requested route distance by "
            f"{distance_error_m:.2f} m (tolerance {distance_tolerance_m:.2f} m)"
        )
        if strict_distance:
            raise ValueError(f"strict distance check failed: {message}")
        warnings.warn(message, RuntimeWarning, stacklevel=2)
    return frame
