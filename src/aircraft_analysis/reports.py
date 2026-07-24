from __future__ import annotations

import csv
import json
from dataclasses import asdict, is_dataclass
from pathlib import Path
from typing import Any


def _serialise(value: Any) -> Any:
    if is_dataclass(value):
        return {key: _serialise(item) for key, item in asdict(value).items()}
    if isinstance(value, dict):
        return {key: _serialise(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_serialise(item) for item in value]
    return value


def write_json(value: Any, destination: str | Path) -> Path:
    path = Path(destination)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(_serialise(value), indent=2), encoding="utf-8")
    return path


def write_performance_csv(rows: list[dict], destination: str | Path) -> Path:
    path = Path(destination)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return path
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    return path


def create_performance_plot(rows: list[dict], destination: str | Path) -> Path | None:
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        return None

    path = Path(destination)
    path.parent.mkdir(parents=True, exist_ok=True)
    plt.figure()
    plt.plot(
        [row["speed_m_s"] for row in rows],
        [row["drag_n"] / 1000.0 for row in rows],
        label="Drag required",
    )
    plt.plot(
        [row["speed_m_s"] for row in rows],
        [row["thrust_available_n"] / 1000.0 for row in rows],
        label="Thrust available",
    )
    plt.xlabel("True airspeed (m/s)")
    plt.ylabel("Force (kN)")
    plt.title("Level-flight thrust requirement")
    plt.legend()
    plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()
    return path
