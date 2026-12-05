# StationWatch hand-over note

We are shipping StationWatch version `v0002`, a random forest with 60 trees
and a maximum depth of eight. It estimates whether a Lakeshore Bike Share
station will run out of bikes in the next hour. In PowerShell, set
`$env:MODEL_ROOT = "registry"` and `$env:MODEL_VERSION = "v0002"`, then run
`python -m stationwatch.serve`. A staff member should decide whether to send a van.

We chose F1 because accuracy can hide missed empty stations. The majority
baseline gets 74.83% validation accuracy but zero F1: it never warns anyone.
We tried six candidates using only validation scores. The depth-eight forest
scored 0.6655 F1, and the depth-ten forest scored 0.6571. They are effectively
tied under our minimum practical difference of 0.01 F1. We chose the higher
validation score; this does not prove it is a better model everywhere.

With the same split and model seeds 42, 43 and 44, the chosen settings had
mean validation F1 of 0.6687, ranging from 0.6655 to 0.6751. The seed-42 repeat
matched exactly. We scored the held-out test rows once after choosing the
winner. Test accuracy was 85.25%, precision 75.10%, recall 61.92% and F1
0.6788. The model found 187 empty stations but missed 115 and gave 62 false
alarms. These missed cases are what accuracy alone hides.

The settings, training fingerprint and library versions are in
`registry/v0002/metadata.json`. Validation runs are written immediately to
`runs/runs.jsonl` and exported to `reports/results.csv`. Run
`python -m stationwatch.cli sweep --config configs/base.yaml` to reproduce the
experiment reports and create new numbered versions. The app check is saved
separately in `reports/app_check.txt`. The training, validation and test sets
have 3,600, 1,200 and 1,200 records respectively.