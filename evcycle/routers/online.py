"""Minimal online router adapters.

Online responses are not used by the fixed manuscript benchmark.
"""

from __future__ import annotations

import os

import numpy as np
import requests

from evcycle.models import RouteData, RouteInput
from evcycle.routers.base import BaseRouter


def _flat_elevation(distance_m: float) -> tuple[np.ndarray, np.ndarray]:
    distance = np.linspace(0.0, distance_m, 101)
    return distance, np.zeros_like(distance)


def _geometry_distance_stations(
    coordinates: list[list[float]], summary_distance_m: float
) -> np.ndarray:
    """Map geometry vertices to provider distance using cumulative geodesic spacing."""
    points = np.asarray(coordinates, dtype=float)
    if points.ndim != 2 or points.shape[0] < 2 or points.shape[1] < 2:
        raise ValueError("route geometry needs at least two longitude/latitude points")

    longitude = np.radians(points[:, 0])
    latitude = np.radians(points[:, 1])
    delta_longitude = np.diff(longitude)
    delta_latitude = np.diff(latitude)
    haversine = (
        np.sin(delta_latitude / 2.0) ** 2
        + np.cos(latitude[:-1])
        * np.cos(latitude[1:])
        * np.sin(delta_longitude / 2.0) ** 2
    )
    segment_distance_m = 2.0 * 6_371_000.0 * np.arcsin(
        np.sqrt(np.clip(haversine, 0.0, 1.0))
    )
    cumulative_distance_m = np.concatenate(([0.0], np.cumsum(segment_distance_m)))
    geometry_distance_m = cumulative_distance_m[-1]
    if not np.isfinite(geometry_distance_m) or geometry_distance_m <= 0.0:
        raise ValueError("route geometry has no positive cumulative distance")
    return cumulative_distance_m * (summary_distance_m / geometry_distance_m)


class OSRMRouter(BaseRouter):
    endpoint = "https://router.project-osrm.org/route/v1/driving"

    def route(self, request: RouteInput) -> RouteData:
        lat1, lon1 = request.origin
        lat2, lon2 = request.destination
        url = f"{self.endpoint}/{lon1},{lat1};{lon2},{lat2}"
        response = requests.get(
            url,
            params={"overview": "false", "steps": "false"},
            timeout=30,
        )
        response.raise_for_status()
        payload = response.json()
        item = payload["routes"][0]
        distance_m = float(item["distance"])
        duration_s = float(item["duration"])
        distance, elevation = _flat_elevation(distance_m)
        nominal = distance_m / duration_s
        return RouteData(
            distance_m=distance_m,
            duration_s=duration_s,
            nominal_speed_ms=nominal,
            speed_limit_ms=max(nominal * 1.35, 16.67),
            road_class="online",
            distance_samples_m=distance,
            elevation_samples_m=elevation,
            provider="OSRM",
        )


class OpenRouteServiceRouter(BaseRouter):
    endpoint = "https://api.heigit.org/openrouteservice/v2/directions/driving-car/geojson"

    def __init__(self, api_key: str | None = None) -> None:
        self.api_key = api_key or os.getenv("ORS_API_KEY")
        if not self.api_key:
            raise ValueError("ORS_API_KEY is required for OpenRouteService")

    def route(self, request: RouteInput) -> RouteData:
        lat1, lon1 = request.origin
        lat2, lon2 = request.destination
        response = requests.post(
            self.endpoint,
            headers={"Authorization": self.api_key, "Content-Type": "application/json"},
            json={"coordinates": [[lon1, lat1], [lon2, lat2]], "elevation": True},
            timeout=45,
        )
        response.raise_for_status()
        feature = response.json()["features"][0]
        summary = feature["properties"]["summary"]
        distance_m = float(summary["distance"])
        duration_s = float(summary["duration"])
        coords = feature["geometry"]["coordinates"]
        if coords and len(coords[0]) >= 3:
            raw_elevation = np.asarray([c[2] for c in coords], dtype=float)
            try:
                distance = _geometry_distance_stations(coords, distance_m)
            except ValueError:
                distance, raw_elevation = _flat_elevation(distance_m)
        else:
            distance, raw_elevation = _flat_elevation(distance_m)
        nominal = distance_m / duration_s
        return RouteData(
            distance_m=distance_m,
            duration_s=duration_s,
            nominal_speed_ms=nominal,
            speed_limit_ms=max(nominal * 1.35, 16.67),
            road_class="online",
            distance_samples_m=distance,
            elevation_samples_m=raw_elevation,
            provider="OpenRouteService",
        )
