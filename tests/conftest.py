"""Shared small model and metadata for fast registry and app tests."""

from dataclasses import asdict
from importlib.metadata import version

import pytest

from stationwatch.config import Config
from stationwatch.data import fingerprint, split_data
from stationwatch.train import fit_model, score_model


@pytest.fixture(scope="session")
def trained_example():
    config = Config()
    train, validation, _ = split_data(config)
    model = fit_model(config, train)
    baseline = fit_model(config, train, baseline=True)
    metadata = {
        "settings": asdict(config),
        "data_fingerprint": fingerprint(train),
        "validation": score_model(model, validation, config.threshold),
        "baseline": score_model(baseline, validation, config.threshold),
        "library_versions": {"scikit-learn": version("scikit-learn")},
    }
    return model, metadata
