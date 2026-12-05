# StationWatch v0002

## Intended use
Warn a bike-share operator one hour before a station may run empty. A person should decide whether to send a van.

## Model
Model type: forest. Warning threshold: 0.5.

## Data
6,000 invented station-hours, with a stratified 60/20/20 split. Eight input features; no real customer or station records.
Training SHA-256: `2985b1501ec4d17ea5b1e5237b342b11e8e5f56bcf59e211edeae1af6d5d9030`.

## Results
Validation F1: baseline 0.0000; model 0.6655. Validation accuracy: baseline 0.7483; model 0.8458.
Test F1: 0.6788; accuracy: 0.8525. Missed empty stations: 115; false alarms: 62. The test rows were scored once, after choosing the model.

## Limits
The model has not seen real stations, unusual storms, holidays, new neighbourhoods, broken sensors or changing travel habits. Probabilities were not separately calibrated. Pilot before using.
