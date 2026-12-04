"""Make one fair split and give the training rows a fingerprint."""

import hashlib

from sklearn.model_selection import train_test_split

from bike_data import TARGET, make_station_hours


def split_data(config):
    rows = make_station_hours()
    train, holdout = train_test_split(
        rows, test_size=0.4, stratify=rows[TARGET], random_state=config.seed
    )
    validation, test = train_test_split(
        holdout,
        test_size=0.5,
        stratify=holdout[TARGET],
        random_state=config.seed,
    )
    return train, validation, test


def fingerprint(train):
    # Sorting by row ID makes the hash independent of row order.
    contents = train.sort_index().to_csv(index=True).encode("utf-8")
    return hashlib.sha256(contents).hexdigest()
