"""Build an honest model card directly from the saved metadata."""

import json
from pathlib import Path


def write_card(folder):
    folder = Path(folder)
    meta = json.loads((folder / "metadata.json").read_text())
    val = meta["validation"]
    base = meta["baseline"]
    test = meta.get("test")
    result = (
        f"Test F1: {test['f1']:.4f}; accuracy: {test['accuracy']:.4f}. "
        f"Missed empty stations: {test['fn']}; false alarms: {test['fp']}. "
        "The test rows were scored once, after choosing the model."
        if test is not None
        else "Validation-only version. Test rows were not scored for this version. "
        f"Validation misses: {val['fn']}; false alarms: {val['fp']}."
    )
    lines = [
        f"# StationWatch {meta['version']}",
        "",
        "## Intended use",
        "Warn a bike-share operator one hour before a station may run empty. "
        "A person should decide whether to send a van.",
        "",
        "## Model",
        f"Model type: {meta['settings']['model_type']}. "
        f"Warning threshold: {meta['settings']['threshold']}.",
        "",
        "## Data",
        "6,000 invented station-hours, with a stratified 60/20/20 split. "
        "Eight input features; no real customer or station records.",
        f"Training SHA-256: `{meta['data_fingerprint']}`.",
        "",
        "## Results",
        f"Validation F1: baseline {base['f1']:.4f}; model {val['f1']:.4f}. "
        f"Validation accuracy: baseline {base['accuracy']:.4f}; "
        f"model {val['accuracy']:.4f}.",
        result,
        "",
        "## Limits",
        "The model has not seen real stations, unusual storms, holidays, "
        "new neighbourhoods, broken sensors or changing travel habits. "
        "Probabilities were not separately calibrated. Pilot before using.",
    ]
    (folder / "MODEL_CARD.md").write_text("\n".join(lines) + "\n")
