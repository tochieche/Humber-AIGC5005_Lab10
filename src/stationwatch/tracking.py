"""Keep a line-by-line experiment diary that survives program exits."""

import json
import subprocess
from pathlib import Path


def code_version():
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


class RunLog:
    def __init__(self, folder):
        self.path = Path(folder) / "runs.jsonl"
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def record(self, run):
        # Append immediately so an interrupted sweep still leaves evidence.
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(run, sort_keys=True) + "\n")

    def read(self):
        if not self.path.exists():
            return []
        return [json.loads(line) for line in self.path.read_text().splitlines()]

    def best(self):
        candidates = [row for row in self.read() if row["stage"] == "candidate"]
        if not candidates:
            raise ValueError("No candidate runs are available")
        return max(candidates, key=lambda row: row["validation"]["f1"])
