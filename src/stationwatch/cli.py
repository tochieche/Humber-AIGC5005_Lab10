"""Run the full experiment, then unlock the test set for the winner only."""

import argparse
import json
from dataclasses import asdict, replace
from importlib.metadata import version
from pathlib import Path
from statistics import mean
from uuid import uuid4

import pandas as pd
import yaml

from stationwatch.config import load_config
from stationwatch.data import fingerprint, split_data
from stationwatch.registry import save_version
from stationwatch.tracking import RunLog, code_version
from stationwatch.train import fit_model, score_model


def sweep(config):
    train, validation, test = split_data(config)
    data_hash = fingerprint(train)
    log = RunLog(config.runs_dir)
    rows = []
    sweep_id = uuid4().hex
    revision = code_version()

    def record(settings, stage, name, baseline=False):
        model = fit_model(settings, train, baseline=baseline)
        metrics = score_model(model, validation, settings.threshold)
        row = {
            "sweep_id": sweep_id,
            "name": name,
            "stage": stage,
            "settings": asdict(settings),
            "split_seed": config.seed,
            "data_fingerprint": data_hash,
            "code_version": revision,
            "validation": metrics,
        }
        log.record(row)
        rows.append(row)
        return model, row

    _, baseline = record(config, "baseline", "majority", baseline=True)
    # Three settings for each model family using the same split.
    candidates = []
    for factor in (0.1, 1.0, 10.0):
        c = config.logistic_c * factor
        cfg = replace(config, model_type="logistic", logistic_c=c)
        candidates.append(record(cfg, "candidate", f"logistic_C{c:g}"))
    for depth in (
        config.forest_depth,
        config.forest_depth + 2,
        config.forest_depth + 4,
    ):
        cfg = replace(config, model_type="forest", forest_depth=depth)
        candidates.append(record(cfg, "candidate", f"forest_depth{depth}"))
    # The highest validation F1 wins. Break exact ties by candidate order.
    ranked = sorted(
        candidates, key=lambda pair: pair[1]["validation"]["f1"], reverse=True
    )
    chosen_model, chosen = ranked[0]
    chosen_cfg = replace(config, **chosen["settings"])
    # Change model seeds
    repeat_scores = []
    for offset in (0, 1, 2):
        seed = (config.seed + offset) % 2**32
        cfg = replace(chosen_cfg, seed=seed)
        _, row = record(cfg, "repeat", f"chosen_seed{seed}")
        repeat_scores.append(row["validation"]["f1"])
    if repeat_scores[0] != chosen["validation"]["f1"]:
        raise RuntimeError("Same-seed experiment did not reproduce")
    low, high = min(repeat_scores), max(repeat_scores)
    # Predefined practical tolerance: at least 0.01 F1, or the seed range.
    tolerance = max(0.01, high - low)
    tied = [
        row["name"]
        for _, row in ranked
        if chosen["validation"]["f1"] - row["validation"]["f1"] <= tolerance
    ]
    libraries = {
        name: version(name)
        for name in ("numpy", "pandas", "scikit-learn", "joblib", "PyYAML", "gradio")
    }

    def metadata(row):
        return {
            **row,
            "baseline": baseline["validation"],
            "library_versions": libraries,
            "split_sizes": [len(train), len(validation), len(test)],
        }

    # Save the strongest other model family as a validation-only comparison.
    other_model, other = next(
        pair
        for pair in ranked
        if pair[1]["settings"]["model_type"] != chosen["settings"]["model_type"]
    )
    first = save_version(config.versions_dir, other_model, metadata(other))
    # Evaluates test rows in the experiment.
    test_metrics = score_model(chosen_model, test, chosen_cfg.threshold)
    summary = {
        "chosen": chosen["name"],
        "settings": chosen["settings"],
        "split_seed": config.seed,
        "data_fingerprint": data_hash,
        "split_sizes": [len(train), len(validation), len(test)],
        "baseline": baseline["validation"],
        "validation": chosen["validation"],
        "repeat_seeds": [(config.seed + n) % 2**32 for n in range(3)],
        "repeat_f1": repeat_scores,
        "repeat_mean": mean(repeat_scores),
        "repeat_range": [low, high],
        "tie_tolerance": tolerance,
        "effectively_tied": tied,
        "test": test_metrics,
        "library_versions": libraries,
    }
    second = save_version(
        config.versions_dir,
        chosen_model,
        dict(metadata(chosen), test=test_metrics, seed_summary=summary),
    )
    reports = Path("reports")
    reports.mkdir(exist_ok=True)
    # Flatten dictionaries to make the experiment table easy to read in Excel.
    pd.json_normalize(rows, sep=".").to_csv(reports / "results.csv", index=False)
    (reports / "final.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(f"Saved {first} and {second}. Winner: {chosen['name']}")
    print(f"Validation F1: {chosen['validation']['f1']:.4f}")
    print(f"Test F1: {test_metrics['f1']:.4f}")
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=["sweep"])
    parser.add_argument("--config", default="configs/base.yaml")
    parser.add_argument("--set", action="append", default=[], metavar="NAME=VALUE")
    args = parser.parse_args()
    try:
        overrides = {}
        for item in args.set:
            key, separator, value = item.partition("=")
            if not separator:
                raise ValueError(f"Invalid override: {item}; use NAME=VALUE")
            overrides[key] = yaml.safe_load(value)
        config = load_config(args.config, overrides)
        sweep(config)
    except (ValueError, yaml.YAMLError) as exc:
        parser.exit(2, f"Settings error: {exc}\n")


if __name__ == "__main__":
    main()
