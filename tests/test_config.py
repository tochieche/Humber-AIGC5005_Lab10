"""Check that settings follow the correct order."""

import pytest

from stationwatch.config import load_config


@pytest.mark.parametrize(
    ("environment", "override", "expected"),
    [
        ({}, {}, 12),
        ({"STATIONWATCH_SEED": "20"}, {}, 20),
        ({"STATIONWATCH_SEED": "20"}, {"seed": 30}, 30),
    ],
)
def test_precedence(tmp_path, environment, override, expected):
    # Each stronger source should win over the earlier one.
    path = tmp_path / "settings.yaml"
    path.write_text("seed: 12\n")
    assert load_config(environ={}).seed == 42
    config = load_config(path, override, environment)
    assert config.seed == expected


@pytest.mark.parametrize(
    ("override", "message"),
    [
        ({"threshold": 2}, "Invalid setting threshold"),
        ({"sead": 1}, "Unknown setting: sead"),
        ({"model_type": "banana"}, "Invalid setting model_type"),
        ({"forest_depth": 0}, "Invalid setting forest_depth"),
    ],
)
def test_invalid_settings(override, message):
    # A mistake should stop the program before any training happens.
    with pytest.raises(ValueError, match=message):
        load_config(overrides=override, environ={})


def test_unknown_environment_setting():
    with pytest.raises(ValueError, match="Unknown setting: sead"):
        load_config(environ={"STATIONWATCH_SEAD": "3"})
