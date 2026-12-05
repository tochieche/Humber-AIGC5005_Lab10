"""Check that the experiment diary survives reopening."""

from stationwatch.tracking import RunLog


def test_log_records_and_finds_best(tmp_path):
    log = RunLog(tmp_path)
    for name, score in (("first", 0.4), ("second", 0.7)):
        log.record(
            {"name": name, "stage": "candidate", "validation": {"f1": score}}
        )
    log.record({"stage": "repeat", "validation": {"f1": 0.9}})
    reopened = RunLog(tmp_path)
    assert len(reopened.read()) == 3
    assert reopened.best()["name"] == "second"
