"""Save numbered models and verify their hashes before loading."""

import hashlib
import json
import re
from pathlib import Path

import joblib

from stationwatch.card import write_card


def file_hash(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def versions(root):
    root = Path(root)
    if not root.exists():
        return []
    return sorted(
        (
            item.name
            for item in root.iterdir()
            if item.is_dir() and re.fullmatch(r"v[0-9]{4,}", item.name)
        ),
        key=lambda name: int(name[1:]),
    )


def save_version(root, model, metadata):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    existing = versions(root)
    number = int(existing[-1][1:]) + 1 if existing else 1
    folder = root / f"v{number:04d}"
    folder.mkdir()
    joblib.dump(model, folder / "model.joblib")
    saved = dict(metadata, version=folder.name)
    saved["model_sha256"] = file_hash(folder / "model.joblib")
    (folder / "metadata.json").write_text(json.dumps(saved, indent=2) + "\n")
    write_card(folder)
    return folder


def load_version(root, version="latest"):
    available = versions(root)
    selected = available[-1] if version == "latest" and available else version
    if selected not in available:
        names = ", ".join(available) or "none"
        raise ValueError(f"Model version {version} not found. Available: {names}")
    folder = Path(root) / selected
    metadata = json.loads((folder / "metadata.json").read_text())
    path = folder / "model.joblib"
    if not path.is_file() or file_hash(path) != metadata["model_sha256"]:
        raise ValueError(f"Model hash mismatch for {selected}; refusing to load")
    return joblib.load(path), metadata
