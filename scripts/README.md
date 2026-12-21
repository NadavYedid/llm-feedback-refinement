# Offline checks and analysis

Run these commands individually from the public repository root after [installation](../README.md). They make no model requests.

| Command | What to expect |
| --- | --- |
| `python scripts/preflight.py` | Checks the public file hashes, workbook row counts, example bank and figure numbers. |
| `python scripts/preflight.py --private` | Adds private file checks, decompressed notebook hashes, population and grade linkage. Requires the companion repository. |
| `python -m unittest discover -s tests -v` | Runs six checks covering cohorts, Holm correction, notebook syntax, position, public inputs and saved tables. |
| `python scripts/run_analysis.py` | Runs the analysis cells in order. Look for 13 CSVs under `runs/local/analysis/`, 21 PNGs under `runs/local/figures/` and `runs/local/figures.zip`. |

Preflight prints `All requested checks passed.` on success. For a hash failure, compare the named file with the same Git revision before proceeding. For a missing private path, check [configuration](../docs/CONFIGURATION.md). Set `THESIS_OUTPUT_ROOT` to a fresh folder to keep previous outputs.
