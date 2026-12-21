# Inputs for example selection

| Folder | How to use the files |
| --- | --- |
| [project_grouping](project_grouping/) | Join semester tags to the assignments in [semester_clusters_k2.csv](project_grouping/semester_clusters_k2.csv). The other tables report classification performance, skipped semesters and pairwise distances. |
| [feature_importance](feature_importance/) | Use the saved Cluster 2 importance table for weighted similarity. See the [model reports](feature_importance/README.md). |
| [example_bank](example_bank/) | The [bank](example_bank/Curated_Bank_C2_ZS_F1_L1.csv) pairs 60 project records with selected Zero-shot feedback. The field `reference_feedback` contains generated text. |

For each project, ten iterations yield 45 unordered pairs. A version earns a win when it wins in both presentation orders. The latest iteration breaks ties for the most wins. For a given target and method, the two-example condition uses the first two entries of the ordered eight-example selection.

Project paths resolve against the private repository. Public analysis of saved judgments needs no project files. Keep historical row order and weights for replay. See [validation](../docs/VALIDATION.md) for differences after recomputation.
