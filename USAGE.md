# Usage

## Deterministic offline generation

The `MockRouter` is for examples and software tests. Its geometry, elevation, speed presets, stop shares, and caps are synthetic fixtures, not observations.

~~~python
from evcycle import CycleMetrics, generate_cycle
from evcycle.export import export_csv

cycle = generate_cycle(
    lat_start=39.9042,
    lon_start=116.4074,
    lat_end=39.9592,
    lon_end=116.4584,
    departure_time="08:00",
    day_of_week="monday",
    month=1,
    router="mock",
    seed=42,
    inverse_duration_scale=1.0,
)
metrics = CycleMetrics.from_frame(cycle)
export_csv(cycle, "cycle.csv", metadata_path="cycle.metadata.json")
~~~

The CSV contains sample columns. The optional JSON sidecar stores the run attributes, including provider and effective target duration, emitted duration, target and integrated distance, signed distance residual, distance tolerance, selected parameters, and a `synthetic_fixture` flag. The CLI writes a sidecar by default and emits a warning when it uses `MockRouter`.

## Parameter semantics

- `inverse_duration_scale` is the canonical control. The implementation uses `effective_duration = provider_duration / inverse_duration_scale`; values above 1 shorten the target duration. It does not mean greater congestion.
- `traffic_multiplier` is a deprecated Python keyword alias. Supplying both names raises `ValueError`; migrate callers to `inverse_duration_scale`.
- `distance_tolerance_m` defaults to 5 m. A residual above tolerance causes a runtime warning by default. Set `strict_distance=True` to raise `ValueError` instead. Strict mode rejects infeasible results; it does not relax the speed cap or change stop allocation.
- `month` is retained as a required compatibility input but is not used by the router or synthesis rules. Changing it does not affect generated output.
- `grade_coefficient` scales the signed preliminary-grade heuristic. Negative grade can increase target speed up to the route-wide cap; this is not a downhill safety or vehicle-dynamics model.
- `elevation_offset_m` is a synthetic perturbation amplitude, not measured elevation uncertainty.
- `day_of_week` accepts a weekday name or an integer from 1 (Monday) to 7 (Sunday).

The default output is a software fixture, not measured driving. Inspect the JSON sidecar before using distance-dependent outputs. Provider duration and emitted duration can differ because the sample count is rounded to a whole second.

## Metrics

`CycleMetrics.from_frame` reports all-sample mean speed (including stopped samples), moving mean speed for samples above 0.5 m/s, idle fraction for samples below 0.5 m/s, acceleration summaries, emitted duration, integrated distance, and `energy_proxy_kwh_per_100km`. The energy calculation clips negative power to zero, assumes one-second samples, and omits regeneration, auxiliaries, and powertrain losses. It is a non-regenerative proxy, not a vehicle-consumption prediction. A per-100-km metric is undefined for nonpositive integrated distance, so the function raises `ValueError`.

## User-defined uncertainty models

`run_monte_carlo(model, n=500, seed=42)` passes dictionaries containing `departure_offset_min`, `elevation_offset_m`, and `inverse_duration_scale` to the supplied model. It does not modify a cycle automatically. `sobol_jansen(model, n_base=1024, seed=42)` passes `inverse_duration_scale` and `grade_coefficient` and returns first- and total-order estimates. `n_base` must be a power of two. These example ranges are not fitted probability distributions.

Neither wrapper filters cap-limited cycles. If the supplied model depends on distance or energy, inspect `frame.attrs["distance_error_m"]`. A model can request strict-distance generation and catch rejected runs, but it must record how infeasible samples are handled; the wrapper does not do this automatically.

## Online routers

- `router="osrm"` requests route distance and duration; elevation is flat in this adapter.
- `router="ors"` requests route distance, duration, and elevation. Set `ORS_API_KEY` in the environment. Geometry vertices are assigned cumulative geodesic stations scaled to the provider summary distance.

The adapters do not consume segment-level speed limits, traffic observations, turn events, or intersection controls. Requests are not cached. Provider settings, terms, availability, and route results can change; use `MockRouter` for credential-free offline repeatability, while retaining the synthetic-data caveat.
