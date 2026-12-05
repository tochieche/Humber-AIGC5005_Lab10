"""A useful model must beat the always-no baseline on F1."""

from stationwatch.config import Config
from stationwatch.data import split_data
from stationwatch.train import fit_model, score_model


def test_forest_beats_baseline():
    config = Config(model_type="forest", forest_depth=8, forest_trees=60)
    train, validation, _ = split_data(config)
    baseline = fit_model(config, train, baseline=True)
    model = fit_model(config, train)
    base_f1 = score_model(baseline, validation, config.threshold)["f1"]
    model_f1 = score_model(model, validation, config.threshold)["f1"]
    assert base_f1 == 0.0
    assert model_f1 > base_f1
