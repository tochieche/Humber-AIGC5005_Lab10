# stationwatch: will this station run out of bikes?

Model card: [registry/v0002/MODEL_CARD.md](registry/v0002/MODEL_CARD.md)

Run (PowerShell):

```powershell
$env:MODEL_ROOT = "registry"
$env:MODEL_VERSION = "v0002"
python -m stationwatch.serve
```

## What it does

StationWatch is like a weather warning, but for bike stations. It uses eight
numbers to estimate the chance that a station will run empty in the next hour.
An operator can decide whether to send a van to add more bikes.

## How to run it

Run every command from the repository root. Install Conda first.

```bash
conda env create -f environment.yml
conda activate lab10-ship-a-model
python -m pip install -e .
python -m stationwatch.cli sweep --config configs/base.yaml
python -m pytest
```

Start the app using the PowerShell commands above or the Bash commands below.
The sweep writes `reports/results.csv` and `reports/final.json` and appends new
versions without touching the original two. It appends to `runs/runs.jsonl`.
Each sweep is an independent reproduction, not another model-selection attempt
using test scores. Run IDs, Git revisions and version numbers naturally change.
The numerical scores should remain the same with the pinned dependencies.
The saved app evidence is in `reports/app_check.txt`; it is a separate live check.

## Configuration

Defaults < YAML file < `STATIONWATCH_*` environment variables < CLI `--set`.
For example: `python -m stationwatch.cli sweep --set seed=42`.
`configs/forest.yaml` is another starting configuration for the sweep.
`.env.example` lists environment names, not secrets. It is a template: export
variables in your shell; the program does not automatically read `.env`.
The frozen Config rejects unknown names and invalid final values.

## Data and split

The unchanged `bike_data.py` creates 6,000 invented rows using its defaults.
There are 1,509 positive labels (25.15%) and 4,491 negative labels. The stratified
split is 3,600 training, 1,200 validation and 1,200 test rows, with seed 42.
The SHA-256 fingerprint records the training rows and their IDs. It does not
contain test rows. The test set is reserved for the chosen model.

## Experiments

We compare the most-common-label baseline with three logistic regressions
(C = 0.1, 1, 10) and three forests (depth = 6, 8, 10; 60 trees each).
F1 balances precision and recall, so a model cannot win simply by saying no.
Baseline validation accuracy is 0.7483, but F1 is 0.0000.
The depth-8 forest wins on validation F1 (0.6655). Depth 10 (0.6571) is within
our predeclared 0.01 minimum practical tie tolerance. We ship the highest
validation score, not a claim that depth 8 is reliably better.
Model seeds 42, 43 and 44 reuse the original split: mean F1 0.6687, range
0.6655–0.6751. The seed-42 repeat exactly matches the original run.
The winner's once-scored test F1 is 0.6788; accuracy is 0.8525, precision
0.7510 and recall 0.6192. It misses 115 empty stations and raises 62 false alarms.
See [REPORT.md](REPORT.md) and `reports/results.csv` for details.

## Versions

- `v0001`: best logistic regression (C=10), validation-only comparison.
- `v0002`: selected random forest, depth 8, with the final test metrics.

Both have metadata, library versions, model SHA-256 and generated model cards.
**Security warning:** joblib files are pickles and can execute code when loaded.
Only load files created by this project in a trusted registry. Do not load
models from strangers. A matching hash detects corruption, not a malicious
person who can replace both the file and its metadata.

## Running the app

Use `MODEL_ROOT` and `MODEL_VERSION` to choose a version. We ship `v0002`.

```bash
export MODEL_ROOT=registry
export MODEL_VERSION=v0002
python -m stationwatch.serve
```

Open http://127.0.0.1:7860. The default example is hour 8, weekday 1,
temperature 14, rain 0, capacity 19, bikes 3, event 0, and restock 360 minutes.
The warning threshold is 0.5. Input limits are practical guardrails, not
proof that every accepted combination occurred in training. For an invalid
version, set `MODEL_VERSION=v9999` and restart; a helpful message is printed.

## Tests

```bash
python -m ruff format --check .
python -m ruff check .
python -m pytest
```

Tests check configuration, splits, repeatability, the baseline, the log,
versioning, damage detection, cards and predictions.

## Limitations

The probabilities have not been calibrated separately.
There are no real location IDs, holidays, broken docks or unusual events.
A real pilot should track missed empty stations, false alarms and calibration.
