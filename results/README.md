# Reproducing the calculations

Use Python 3.12 from the repository root. All the input probabilities are generated locally. No quantum device or account is required.

```sh
python -m pip install -r requirements.txt
python -m unittest -v
python render.py
```

This reads the saved CSVs and redraws the five figures. The second panel of [comparison.png](comparison.png) is calculated from the reflection of the rates in [sweep.csv](sweep.csv). Use `python render.py --pdf` for PDF versions of every plot. The three-qubit [comparison.pdf](comparison.pdf) is included by default.

## Regenerating the tables

The following commands overwrite the corresponding results. The first command is the most expensive. Changing the worker count leaves the random stream for each cell unchanged.

```sh
python grid.py --workers 4
python validate_grid.py
python benchmark.py
python distance.py
python calibration.py
python render.py
python -m unittest -v
```

| Calculation | Outputs | Details |
|---|---|---|
| Main grid | [Tables and column definitions](grid/README.md), [heatmaps](grid/heatmaps.png) | [Feasibility and profile sampling](../docs/grid.md) |
| Checks on the grid | [Convergence](grid/convergence.csv), [profile spread](grid/spread.png), [samplers](grid/samplers.csv), [trials](grid/trials.csv) | [Independent checks](../docs/grid.md#additional-checks) |
| Three qubits | [Sweep](sweep.csv), [validation](validation.csv), [figure](comparison.png) | [Experiment log](../docs/experiment.md) |
| Supplementary distance study | [Table](distance.csv), [figure](distance.png) | [Profile construction](../docs/distance.md) |
| Calibration errors | [Table](calibration.csv), [figure](calibration.png) | [Estimation errors and uncertainty](../docs/calibration.md) |

With Node.js installed, these commands also compare all 150 rows of the supplementary distance study with an independent implementation. Run in a shell that redirects output as UTF-8.

```sh
node check.js > reference.csv
python distance.py --reference reference.csv
```

The [GitHub workflow](../.github/workflows/test.yml) checks the saved grid, recomputes selected cells, reruns the validation and supplementary studies and renders the figures. A complete grid rerun is a separate local check.
