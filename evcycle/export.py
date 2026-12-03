"""Output helpers."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


def export_csv(
    frame: pd.DataFrame,
    path: str | Path,
    *,
    metadata_path: str | Path | None = None,
) -> Path:
    """Write cycle columns and, optionally, DataFrame attributes as JSON."""
    output = Path(path)
    output.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(output, index=False)
    if metadata_path is not None:
        metadata_output = Path(metadata_path)
        metadata_output.parent.mkdir(parents=True, exist_ok=True)
        metadata_output.write_text(
            json.dumps(frame.attrs, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
    return output
