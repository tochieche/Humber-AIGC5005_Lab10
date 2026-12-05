"""Check that the same seed produces the same experiment."""

from stationwatch.config import Config
from stationwatch.data import fingerprint, split_data
from stationwatch.train import fit_model, score_model


def test_same_seed_metrics_and_fingerprint():
    config = Config(model_type="forest", forest_depth=8, forest_trees=15)
    train_a, val_a, _ = split_data(config)
    train_b, val_b, _ = split_data(config)
    assert fingerprint(train_a) == fingerprint(train_b)
    first = score_model(fit_model(config, train_a), val_a, config.threshold)
    second = score_model(fit_model(config, train_b), val_b, config.threshold)
    assert first == second
    changed, _, _ = split_data(Config(seed=43))
    assert fingerprint(train_a) != fingerprint(changed)
