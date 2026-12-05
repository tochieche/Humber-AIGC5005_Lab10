"""Load one trusted model version and show a simple Gradio form."""

import math
import os

import gradio as gr
import pandas as pd

from bike_data import FEATURES
from stationwatch.registry import load_version

# Practical input limits, not proof that all these values occurred in training.
BOUNDS = {
    "hour": (5, 22, True),
    "weekday": (0, 6, True),
    "temp_c": (-40, 60, False),
    "rain_mm": (0, 100, False),
    "capacity": (15, 35, True),
    "bikes_now": (0, 35, True),
    "event_nearby": (0, 1, True),
    "minutes_since_restock": (0, 719, True),
}


def predict(model, *values):
    """Return a probability or a friendly input message."""
    if len(values) != len(FEATURES):
        return "Input error: all eight values are required."
    inputs = {}
    for name, value in zip(FEATURES, values, strict=True):
        if value is None or value == "":
            return f"Input error: {name} is missing."
        low, high, integer = BOUNDS[name]
        try:
            number = float(value)
        except (TypeError, ValueError):
            return f"Input error: {name} must be a number."
        if not math.isfinite(number) or not low <= number <= high:
            return f"Input error: {name} must be between {low} and {high}."
        if integer and not number.is_integer():
            return f"Input error: {name} must be a whole number."
        inputs[name] = number
    if inputs["capacity"] not in (15, 19, 23, 27, 35):
        return "Input error: capacity must be 15, 19, 23, 27 or 35."
    if inputs["bikes_now"] > inputs["capacity"]:
        return "Input error: bikes_now cannot exceed capacity."
    frame = pd.DataFrame([inputs], columns=FEATURES)
    return float(model.predict_proba(frame)[0, 1])


def build_app(model, metadata):
    def respond(*values):
        result = predict(model, *values)
        if isinstance(result, str):
            return result
        threshold = metadata["settings"]["threshold"]
        warning = (
            "Warning: consider restocking" if result >= threshold else "No warning"
        )
        return f"Chance of running empty: {result:.2%} | {warning}"

    defaults = (8, 1, 14, 0, 19, 3, 0, 360)
    return gr.Interface(
        fn=respond,
        inputs=[
            gr.Number(label=name, value=value)
            for name, value in zip(FEATURES, defaults, strict=True)
        ],
        outputs=gr.Textbox(label="One-hour prediction"),
        title=f"StationWatch {metadata['version']}",
        description="Enter all eight numbers to check a station.",
    )


def main():
    root = os.environ.get("MODEL_ROOT", "registry")
    selected = os.environ.get("MODEL_VERSION", "v0002")
    try:
        model, metadata = load_version(root, selected)
    except (ValueError, OSError, KeyError) as exc:
        raise SystemExit(f"Startup error: {exc}") from None
    print(
        f"StationWatch serving {metadata['version']} on http://127.0.0.1:7860",
        flush=True,
    )
    build_app(model, metadata).launch(
        server_name="127.0.0.1", server_port=7860, share=False
    )


if __name__ == "__main__":
    main()
