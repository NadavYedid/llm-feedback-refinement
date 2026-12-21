# Execution guide

## A. Reproduce the reported analysis

Install `requirements.txt` and run `python scripts/run_analysis.py`, or execute `notebooks/07_results_analysis/Article_Graphs.ipynb` in order. This uses the five saved public result workbooks. It requires neither private project data nor an API key.

Numerical tables are saved to `OUTPUT_ROOT/analysis/`, PNGs to `OUTPUT_ROOT/figures/`, and a ZIP contains the 21 selected figures. Main figures are numbered 3-9; appendix figures are numbered 10-23. Rendering does not rely on notebook outputs being saved first.

## B. Run a new experiment using the historical target population

Obtain authorized access to the private repository, configure its location, and run `python scripts/preflight.py --private`. Use the supplied historical datasets, semester assignments, and feature weights. Their row ordering is part of the recorded experiment and must be retained.

The exact generator settings for the two families are:

```python
# Zero-shot
N_RUNS = 60
J_values = [0]
METHODS_BY_CLUSTER = {2: ["random"]}

# Few-shot
N_RUNS = 30
J_values = [2, 8]
METHODS_BY_CLUSTER = {2: ["random", "similarity", "weighted_similarity"]}
```

1. **Zero-shot generation:** open `Feedback_Generator.ipynb`; set `N_RUNS=60`, `J_values=[0]`, and Cluster 2 with the Zero-shot selection configuration described in that notebook. Keep previous feedback and length control enabled, `K_max=10`, and the recorded evaluator threshold. Supply your own API key and execute the notebook. New results and checkpoints go to `OUTPUT_ROOT/feedback_generation/zero_shot/`.
2. **Zero-shot A/B:** point `THESIS_ZS_GENERATION_FILE` to the newly generated workbook. In `Pairwise_AB_By_K.ipynb`, set `SOURCE_RESULT_FILE=saved_result("zs_generation")`, use the full run mode and swapped positions, then run. This compares every pair of the ten iterations for each Zero-shot target.
3. **Example bank:** point `THESIS_ZS_AB_FILE` to that new A/B workbook. Run `Build_Example_Bank.ipynb`. The supplied bank is checked in the historical replay; set `WRITE_BANK=True` to write a newly reconstructed bank under `OUTPUT_ROOT/data/example_bank/`. Use `THESIS_EXAMPLE_BANK` to select that new bank for the next stage.
4. **Few-shot generation:** reopen or restart `Feedback_Generator.ipynb`; set `N_RUNS=30`, `J_values=[2,8]`, and Random, Similarity, and Weighted Similarity for Cluster 2. The eight examples are selected first; the two-example set is its ordered prefix. Keep examples fixed within each chain.
5. **Few-shot A/B:** point `THESIS_FS_GENERATION_FILE` to the new Few-shot workbook. Run `Pairwise_AB_By_K.ipynb` with `SOURCE_RESULT_FILE=saved_result("fs_generation")`, full mode, and swapped positions.
6. **Cross-condition A/B:** use the new Zero-shot and Few-shot generation files in `Pairwise_AB_Cross_Condition.ipynb`. The target and iteration identities are validated before judging.
7. **Analyze the new results:** set the three A/B input overrides and the two generation-file overrides, restart the analysis notebook, and run all cells.

Live generation, repair, evaluation, memory updating, and A/B judging incur charges on the runner's own account. Availability of the recorded model identifiers depends on their API account. New LLM outputs may differ from the saved outputs.

The notebooks retain checkpoint support for resuming the same new experiment. Import from smaller historical experiments is disabled by default. The released historical workbooks are not copied into a new run's checkpoints.

## C. Optional preparation and modeling

`Data_Preparation_Pipeline.ipynb` reads the private projects and raw grades and writes new preparation artifacts to `OUTPUT_ROOT/prepared/`. It does not overwrite the frozen private datasets. `Semester_Grouping_and_Classification.ipynb` and `Features_Influence_Classification.ipynb` read frozen inputs by default and write newly computed outputs separately. `Descriptive_Statistics.ipynb` summarizes the frozen unified dataset.

To study a fully regenerated dataset, explicitly set `THESIS_DATASETS_ROOT` to the regenerated directory, then set the grouping and feature overrides for subsequent stages. Compare population, metadata, grades, and cluster membership before using these new inputs to describe the historical experiment. Current anonymized notebooks and raw preparation are not asserted to regenerate every historical metadata field exactly.

## Input protection

Each notebook starts in a fresh namespace. Change configuration before executing its remaining cells. Run each notebook in order from the first cell. Do not mix checkpoints from different experimental configurations or overwrite saved historical results with a new run.
