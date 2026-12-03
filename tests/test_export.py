import json

from evcycle import generate_cycle
from evcycle.export import export_csv


def test_export_csv_can_write_run_metadata_sidecar(tmp_path):
    frame = generate_cycle(
        lat_start=39.9042,
        lon_start=116.4074,
        lat_end=39.9592,
        lon_end=116.4584,
        departure_time="08:00",
        day_of_week="monday",
        month=1,
        router="mock",
        seed=42,
    )
    csv_path = tmp_path / "cycle.csv"
    metadata_path = tmp_path / "cycle.metadata.json"

    export_csv(frame, csv_path, metadata_path=metadata_path)

    assert csv_path.exists()
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    assert metadata["router"] == "MockRouter"
    assert metadata["seed"] == 42
    assert "distance_error_m" in metadata
    assert metadata["synthetic_fixture"] is True
    assert metadata["emitted_duration_s"] == frame["time_s"].iloc[-1]
