# Research notebooks

For the published results, start with **Article_Graphs**. It runs offline with the five saved workbooks and baseline CSV. For new feedback, follow the sequence below. Each notebook starts in a fresh kernel. Run its cells in order.

| Notebook | Input | Output |
| --- | --- | --- |
| [Data_Preparation_Pipeline](01_data_preparation/Data_Preparation_Pipeline.ipynb) | Private submissions and raw grades | Prepared tables and notebook metadata |
| [Features_Influence_Classification](02_project_grouping/Features_Influence_Classification.ipynb) | Unified dataset and semester assignments | Cluster models and permutation importance |
| [Semester_Grouping_and_Classification](02_project_grouping/Semester_Grouping_and_Classification.ipynb) | Unified dataset | Semester distances, two clusters and grade-class metrics |
| [Descriptive_Statistics](03_descriptive_statistics/Descriptive_Statistics.ipynb) | Unified dataset with rubric scores | Semester and year summaries and effect sizes |
| [Feedback_Generator](04_feedback_generation/Feedback_Generator.ipynb) | Private Cluster 2 projects and optional examples | Feedback, evaluator scores and checkpoints |
| [Simple_Baseline_Feedback_Generator](04_feedback_generation/Simple_Baseline_Feedback_Generator.ipynb) | Restricted projects and zero-shot target order | Ten responses per project and resumable checkpoints |
| [Baseline_AB_Cross_Condition](05_pairwise_evaluation/Baseline_AB_Cross_Condition.ipynb) | Restricted projects, baseline and selected condition | Matched judgments in both orders |
| [Pairwise_AB_By_K](05_pairwise_evaluation/Pairwise_AB_By_K.ipynb) | Feedback from one experiment family | Within-condition comparisons across iterations |
| [Pairwise_AB_Cross_Condition](05_pairwise_evaluation/Pairwise_AB_Cross_Condition.ipynb) | Both generation workbooks | Comparisons across conditions at the same iteration |
| [Build_Example_Bank](06_example_bank/Build_Example_Bank.ipynb) | Zero-shot generations and judgments | Selected feedback for each example project |
| [Article_Graphs](07_results_analysis/Article_Graphs.ipynb) | Five saved workbooks and baseline CSV | Inference tables, figures and ZIP archive |

## Running a new study

1. With private access, use the frozen datasets or prepare data, group semesters, then estimate feature importance. Descriptive statistics can run independently.
2. Generate Zero-shot feedback and run **Pairwise_AB_By_K**. Build the example bank from those results.
3. Generate Few-shot feedback with that bank. Run **Pairwise_AB_By_K** again, then **Pairwise_AB_Cross_Condition** with both families.
4. Point all five workbook settings at the new outputs before running **Article_Graphs**. For a different cohort, also supply matching baseline judgments via `THESIS_BASELINE_PAIRS_FILE`.

Generation and judging can incur API charges and send project content to the model provider. Use authorized data only. See the [exact settings](../docs/REPRODUCING.md) and [path overrides](../docs/CONFIGURATION.md).
