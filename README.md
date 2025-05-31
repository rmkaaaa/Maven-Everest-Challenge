# Everest expeditions by season and decade

[Challenge](https://mavenanalytics.io/challenges/maven-everest-challenge)

## Method

Use the [public archive](https://github.com/Sima-Mishra/Maven-Everest-Challenge). SQLite groups member rows by expedition ID and year before joining. IDs recur across centuries. Missing or conflicting years leave gaps in roster totals, especially before 2000. Expedition outcomes come directly from termreason.

## Results

Of 2,347 Everest expeditions, 1,490 recorded main summit success. Spring had 1,420 of 2,059 and autumn 62 of 230. Season and oxygen comparisons are descriptive. Team composition and routes vary. The last decade ends in 2024.

[Results table](scores.csv)

Доли рассчитаны по экспедициям. Списки участников неполны.

## Reproduce

Place the CSV files listed in inputs.sha256 under `data/`. From the repository root, use Python 3.12 in a fresh virtual environment.

```sh
python -m pip install -r requirements.txt
shasum -a 256 -c inputs.sha256
OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1 python train.py
python -m unittest
```

Only aggregate results are tracked.

Git author and committer dates were reconstructed retrospectively to reflect a 2025 study schedule.
