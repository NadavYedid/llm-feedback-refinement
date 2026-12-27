# Execution guide

Use section A to recover the reported tables and figures. For historical selection, retain the saved datasets, example bank and weights. Section B describes a new paid experiment. Section C rebuilds the inputs offline for a sensitivity analysis. See [validation results](VALIDATION.md) for the observed differences.

## A. Reproduce the reported analysis

Install `requirements.txt` and run `python scripts/run_analysis.py`, or execute `notebooks/07_results_analysis/Article_Graphs.ipynb` in order. This uses the five saved public result workbooks and the baseline CSV. It requires neither private project data nor an API key.

Numerical tables are saved to `OUTPUT_ROOT/analysis/`, PNGs to `OUTPUT_ROOT/figures/`, and a ZIP contains the 22 selected figures. Main figures are numbered 3-10; appendix figures are numbered 10-23. Figure 10 uses 400 DPI. The other PNGs use 100 DPI to match the reference files. Compare tables with `results/analysis/` and PNGs with `figures/main/` and `figures/appendix/`. Clear any workbook overrides before replaying the published analysis.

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

## C. Rebuild upstream inputs offline

Use a separate output directory and authorized access to the private repository. The example below uses paths relative to the public repository root. Set the variables in the kernel environment before importing the path helpers. Restart the kernel at each stage and retain the applicable settings. Keep the saved workbook paths for bank construction.

1. Set `THESIS_OUTPUT_ROOT=runs/rebuild`. Run `Data_Preparation_Pipeline.ipynb` with the private raw grades and notebooks. Check for 283 matched records and no duplicate semester/project keys.
2. Set `THESIS_DATASETS_ROOT=runs/rebuild/prepared/datasets`. Run `Semester_Grouping_and_Classification.ipynb` and `Descriptive_Statistics.ipynb`. Compare the cluster assignments, project order and grade summaries with the historical tables.
3. Keep the unified dataset setting and set `THESIS_GROUPING_ROOT=runs/rebuild/project_grouping`. Run `Features_Influence_Classification.ipynb`. Compare the selected models and feature weights before using them.
4. Switch `THESIS_DATASETS_ROOT` to `runs/rebuild/project_grouping`, where the cluster-specific CSVs were written. Run `Build_Example_Bank.ipynb` with `WRITE_BANK=True` and the saved Zero-shot judgments. The rebuilt bank goes to `runs/rebuild/data/example_bank/`.
5. To use the rebuilt inputs for selection, keep the cluster-specific dataset setting and set `THESIS_FEATURE_ROOT=runs/rebuild/feature_importance` and `THESIS_EXAMPLE_BANK=runs/rebuild/data/example_bank/Curated_Bank_C2_ZS_F1_L1.csv`. Stop before live generation to avoid API charges. Clear these overrides before switching back to historical inputs.

For an offline check of the historical bank alone, use the default paths and run `Build_Example_Bank.ipynb` with `WRITE_BANK=False`. The notebook compares the reconstructed bank with the saved CSV.

## Input protection

Keep private outputs under the same access restrictions as their inputs. Use a fresh output directory for each independent experiment and reuse checkpoints only with the same configuration. Preserve the historical row order and keep the original datasets, weights and workbooks unchanged.

## Figure 10 and the two baseline contrasts

Section 7 reads the [baseline pair extract](../results/pairwise_evaluation/Simple_Baseline_Pairs.csv). It contains only project indices, iterations, condition IDs, presentation orders, status and decisions. The historical ID `Naive` denotes the simple iterative baseline. The public extract supports statistical replay without the full feedback workbooks or any model calls.

For each condition, the notebook checks 30 projects at ten iterations against the original project grid. It reconstructs consensus from the two presentation orders and excludes discordant pairs from win shares. Zero-shot won 153 of 222 decided pairs and J=2 Similarity won 163 of 223. Figure 10 averages within-project rates with equal project weights. Its filename retains `Pooled` for compatibility with the manuscript. The bars represent project means. The two exploratory contrasts have their own Holm correction and do not enter the original position or length diagnostics.

## Generating and judging baseline feedback

For offline analysis, use the existing CSV directly. To inspect the responses, join each decision to [the baseline workbook](../results/feedback_generation/simple_baseline/Simple_Baseline_Feedback.xlsx) on `I`, `Target_Row_Index` and iteration (`K` in the CSV, `k` in Excel). The score line is generated by the model and removed before judging. The release excludes checkpoint drafts, judge explanations and student submissions.

Both notebooks below default to `CHECK` and require access to the restricted dataset and projects. Run from the cloned repository with the dependencies installed. Paid modes require `OPENAI_API_KEY` and model access. Use a separate output root for independent runs.

1. [Generate feedback](../notebooks/04_feedback_generation/Simple_Baseline_Feedback_Generator.ipynb) with a simple initial request and no examples. Later requests receive the notebook and preceding draft without its score, before length editing. The generator checks the target order against the zero-shot workbook. Use `PILOT` for two iterations on one project or `FULL` for all 300 responses.
2. [Evaluate matched pairs](../notebooks/05_pairwise_evaluation/Baseline_AB_Cross_Condition.ipynb) once with `ZS` and once with `FS_J2_S`. By default both runs read the released responses. Set `BASELINE_PATH` to a new complete workbook to evaluate regenerated feedback. The original few-shot presentation order uses separate seeded assignments for projects 1-10 and 11-30. Each full comparison judges 300 pairs in both orders.
3. New workbooks and checkpoints stay under `OUTPUT_ROOT/simple_baseline`. To analyze new decisions, concatenate the two completed first sheets using the published CSV columns and set `THESIS_BASELINE_PAIRS_FILE` to the resulting CSV path before starting Article_Graphs. Model outputs can vary between runs.
