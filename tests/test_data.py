"""Make sure each record belongs to just one group."""

from stationwatch.config import Config
from stationwatch.data import split_data


def test_split_sizes_and_no_overlap():
    train, validation, test = split_data(Config())
    assert [len(train), len(validation), len(test)] == [3600, 1200, 1200]
    a, b, c = set(train.index), set(validation.index), set(test.index)
    assert not (a & b or a & c or b & c)
    assert len(a | b | c) == 6000
    for part in (train, validation, test):
        assert 0.24 < part["runs_empty"].mean() < 0.27
