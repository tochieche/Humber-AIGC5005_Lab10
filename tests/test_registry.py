"""Check that model versions never overwrite each other."""

import pytest

from stationwatch.registry import load_version, save_version


def test_two_versions_and_latest(tmp_path, trained_example):
    model, metadata = trained_example
    first = save_version(tmp_path, model, metadata)
    original = (first / "metadata.json").read_bytes()
    second = save_version(tmp_path, model, metadata)
    assert (first.name, second.name) == ("v0001", "v0002")
    assert (first / "metadata.json").read_bytes() == original
    _, named = load_version(tmp_path, "v0001")
    _, latest = load_version(tmp_path, "latest")
    assert named["version"] == "v0001"
    assert latest["version"] == "v0002"


def test_damaged_model_refused(tmp_path, trained_example):
    model, metadata = trained_example
    folder = save_version(tmp_path, model, metadata)
    path = folder / "model.joblib"
    with path.open("ab") as handle:
        handle.write(b"X")
    with pytest.raises(ValueError, match="Model hash mismatch"):
        load_version(tmp_path, folder.name)


def test_unknown_version_message(tmp_path, trained_example):
    model, metadata = trained_example
    save_version(tmp_path, model, metadata)
    with pytest.raises(ValueError, match="v9999.*Available: v0001"):
        load_version(tmp_path, "v9999")
