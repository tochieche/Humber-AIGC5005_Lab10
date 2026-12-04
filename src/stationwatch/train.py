"""Train models and measure how well they spot empty stations."""

from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from bike_data import FEATURES, TARGET


def fit_model(config, train, baseline=False):
    if baseline:
        model = DummyClassifier(strategy="most_frequent")
    elif config.model_type == "logistic":
        # Scaling helps logistic regression learn from differently sized inputs.
        model = make_pipeline(
            StandardScaler(),
            LogisticRegression(C=config.logistic_c, random_state=config.seed),
        )
    else:
        model = RandomForestClassifier(
            n_estimators=config.forest_trees,
            max_depth=config.forest_depth,
            random_state=config.seed,
            n_jobs=1,
        )
    model.fit(train[FEATURES], train[TARGET])
    return model


def score_model(model, rows, threshold):
    # F1 balances missed empty stations and unnecessary van trips.
    actual = rows[TARGET]
    probability = model.predict_proba(rows[FEATURES])[:, 1]
    predicted = (probability >= threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(actual, predicted, labels=[0, 1]).ravel()
    return {
        "accuracy": float(accuracy_score(actual, predicted)),
        "precision": float(precision_score(actual, predicted, zero_division=0)),
        "recall": float(recall_score(actual, predicted, zero_division=0)),
        "f1": float(f1_score(actual, predicted, zero_division=0)),
        "tn": int(tn),
        "fp": int(fp),
        "fn": int(fn),
        "tp": int(tp),
    }
