"""Callable Monte Carlo and Sobol--Jansen utilities."""

from __future__ import annotations

from collections.abc import Callable, Mapping

import numpy as np
import pandas as pd
from scipy.stats import qmc


def monte_carlo_inputs(n: int = 500, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    return pd.DataFrame(
        {
            "departure_offset_min": rng.uniform(-30.0, 30.0, n),
            "elevation_offset_m": rng.uniform(-5.0, 5.0, n),
            "inverse_duration_scale": rng.uniform(0.8, 1.2, n),
        }
    )


def run_monte_carlo(
    model: Callable[[Mapping[str, float]], Mapping[str, float]],
    n: int = 500,
    seed: int = 42,
) -> pd.DataFrame:
    rows = []
    for params in monte_carlo_inputs(n=n, seed=seed).to_dict(orient="records"):
        rows.append({**params, **model(params)})
    return pd.DataFrame(rows)


def sobol_jansen(
    model: Callable[[Mapping[str, float]], float],
    n_base: int = 1024,
    seed: int = 42,
) -> pd.DataFrame:
    """Estimate first- and total-order indices for traffic and grade inputs.

    ``n_base`` must be a power of two so the scrambled Sobol net retains its
    balance properties. For two inputs, the estimator evaluates the model
    ``n_base * (2 + 2)`` times.
    """
    if n_base < 2 or n_base & (n_base - 1):
        raise ValueError("n_base must be a power of two greater than one")
    # Generate A and B as one 2d-dimensional Sobol design. Splitting a
    # consecutive 2d sequence into two blocks can retain unwanted dependence.
    sampler = qmc.Sobol(d=4, scramble=True, seed=seed)
    unit = sampler.random_base2(m=n_base.bit_length() - 1)
    a = unit[:, :2]
    b = unit[:, 2:]

    def transform(row: np.ndarray) -> dict[str, float]:
        return {
            "inverse_duration_scale": 0.5 + row[0],
            "grade_coefficient": 0.5 + row[1],
        }

    f_a = np.fromiter((model(transform(row)) for row in a), dtype=float, count=len(a))
    f_b = np.fromiter((model(transform(row)) for row in b), dtype=float, count=len(b))
    variance = float(np.var(np.concatenate([f_a, f_b]), ddof=1))
    if variance <= 0:
        raise ValueError("model output variance must be positive")

    records = []
    names = ["inverse_duration_scale", "grade_coefficient"]
    for index, name in enumerate(names):
        ab = a.copy()
        ab[:, index] = b[:, index]
        f_ab = np.fromiter((model(transform(row)) for row in ab), dtype=float, count=len(ab))
        first = 1.0 - np.mean((f_b - f_ab) ** 2) / (2.0 * variance)
        total = np.mean((f_a - f_ab) ** 2) / (2.0 * variance)
        records.append({"parameter": name, "S1": float(first), "ST": float(total)})
    return pd.DataFrame(records)
