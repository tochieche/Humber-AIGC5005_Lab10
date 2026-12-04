"""Read settings from weakest to strongest and reject bad values early."""

import math
import os
from dataclasses import dataclass, fields
from pathlib import Path

import yaml


@dataclass(frozen=True)
class Config:
    seed: int = 42
    model_type: str = "logistic"
    logistic_c: float = 1.0
    forest_depth: int = 6
    forest_trees: int = 60
    threshold: float = 0.5
    runs_dir: str = "runs"
    versions_dir: str = "registry"

    def __post_init__(self):
        # A frozen object cannot be changed by accident after this check.
        for name in ("seed", "forest_depth", "forest_trees"):
            value = getattr(self, name)
            if type(value) is not int or value < (0 if name == "seed" else 1):
                raise ValueError(f"Invalid setting {name}: {value!r}")
        if self.seed > 2**32 - 1:
            raise ValueError("Invalid setting seed: must fit in 32 bits")
        if self.model_type not in ("logistic", "forest"):
            raise ValueError("Invalid setting model_type: use logistic or forest")
        for name in ("logistic_c", "threshold"):
            value = getattr(self, name)
            if type(value) not in (int, float) or not math.isfinite(value):
                raise ValueError(f"Invalid setting {name}: expected a number")
            if value <= 0 or (name == "threshold" and value >= 1):
                raise ValueError(f"Invalid setting {name}: {value}")
        for name in ("runs_dir", "versions_dir"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"Invalid setting {name}: expected a folder")


def load_config(path=None, overrides=None, environ=None):
    """Defaults < YAML < environment < command-line overrides."""
    known = {field.name for field in fields(Config)}
    values = {}

    def update(layer):
        if not isinstance(layer, dict):
            raise ValueError("Settings must be a mapping of names to values")
        for name, value in layer.items():
            if name not in known:
                raise ValueError(f"Unknown setting: {name}")
            values[name] = value

    if path is not None:
        try:
            contents = yaml.safe_load(Path(path).read_text(encoding="utf-8"))
        except (OSError, yaml.YAMLError) as exc:
            raise ValueError(f"Cannot read settings file: {exc}") from exc
        update({} if contents is None else contents)
    env = os.environ if environ is None else environ
    for name, value in env.items():
        if name.startswith("STATIONWATCH_"):
            key = name.removeprefix("STATIONWATCH_").lower()
            try:
                parsed = yaml.safe_load(value)
            except yaml.YAMLError as exc:
                raise ValueError(f"Invalid setting {key}: {value}") from exc
            update({key: parsed})
    update({} if overrides is None else overrides)
    return Config(**values)
