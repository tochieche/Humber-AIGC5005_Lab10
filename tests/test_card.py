"""Make sure the generated card explains the model honestly."""

from stationwatch.registry import save_version


def test_model_card_headings_and_baseline(tmp_path, trained_example):
    model, metadata = trained_example
    folder = save_version(tmp_path, model, metadata)
    card = (folder / "MODEL_CARD.md").read_text()
    for heading in ("Intended use", "Model", "Data", "Results", "Limits"):
        assert f"## {heading}\n" in card
    assert "baseline 0.0000" in card
    assert "Test rows were not scored" in card
    assert metadata["data_fingerprint"] in card
