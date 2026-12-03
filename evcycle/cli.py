"""Command-line interface."""

from __future__ import annotations

from pathlib import Path

import click

from evcycle.api import generate_cycle
from evcycle.export import export_csv


@click.group()
def main() -> None:
    """Generate route-based EV driving-cycle inputs."""


@main.command()
@click.option("--lat-start", type=float, required=True)
@click.option("--lon-start", type=float, required=True)
@click.option("--lat-end", type=float, required=True)
@click.option("--lon-end", type=float, required=True)
@click.option("--departure-time", default="08:00", show_default=True)
@click.option("--day-of-week", default="monday", show_default=True)
@click.option(
    "--month",
    type=int,
    default=1,
    show_default=True,
    help="Accepted for interface compatibility; currently unused.",
)
@click.option("--router", default="mock", show_default=True)
@click.option("--seed", type=int, default=42, show_default=True)
@click.option(
    "--inverse-duration-scale",
    type=click.FloatRange(min=0.0, min_open=True),
    default=1.0,
    show_default=True,
    help="Divide provider duration by this value; values above 1 shorten it.",
)
@click.option(
    "--distance-tolerance-m",
    type=click.FloatRange(min=0.0, min_open=True),
    default=5.0,
    show_default=True,
)
@click.option("--strict-distance", is_flag=True, help="Fail if the distance tolerance is exceeded.")
@click.option("--output", type=click.Path(path_type=Path), default=Path("cycle.csv"))
def generate(
    lat_start: float,
    lon_start: float,
    lat_end: float,
    lon_end: float,
    departure_time: str,
    day_of_week: str,
    month: int,
    router: str,
    seed: int,
    inverse_duration_scale: float,
    distance_tolerance_m: float,
    strict_distance: bool,
    output: Path,
) -> None:
    """Generate one cycle and save a CSV file plus run metadata."""
    try:
        frame = generate_cycle(
            lat_start=lat_start,
            lon_start=lon_start,
            lat_end=lat_end,
            lon_end=lon_end,
            departure_time=departure_time,
            day_of_week=day_of_week,
            month=month,
            router=router,
            seed=seed,
            inverse_duration_scale=inverse_duration_scale,
            distance_tolerance_m=distance_tolerance_m,
            strict_distance=strict_distance,
        )
    except ValueError as exc:
        raise click.ClickException(str(exc)) from exc
    metadata = output.with_suffix(output.suffix + ".metadata.json")
    export_csv(frame, output, metadata_path=metadata)
    click.echo("NOTE: --month is retained for compatibility and currently has no effect.", err=True)
    if frame.attrs["synthetic_fixture"]:
        click.echo(
            "WARNING: MockRouter output is a deterministic synthetic fixture, "
            "not measured driving or validation.",
            err=True,
        )
    click.echo(f"saved {len(frame)} samples to {output}")
    click.echo(f"saved run metadata to {metadata}")


if __name__ == "__main__":
    main()
