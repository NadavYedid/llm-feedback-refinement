# Saved results

[Workbook paths](../config/result_files.json) point to the six historical workbooks and the baseline comparison extract. Use the keys below when tracing a table back to its source.

| Key | Rows | One row represents |
| --- | ---: | --- |
| baseline_generation | 300 | Accepted feedback, model score line, project keys, word count and feedback hash |
| baseline_pairs | 600 | One project and iteration compared with the simple baseline in two orders |
| zs_generation | 600 | One of ten iterations for each of 60 projects |
| fs_generation | 1,800 | One project, iteration and Few-shot condition across 30 projects and six conditions |
| zs_ab | 2,700 | One of 45 iteration pairs per project |
| fs_ab | 8,100 | One iteration pair within a project and Few-shot condition |
| cross_ab | 6,300 | One of 21 condition pairs at fixed project and iteration |

In filenames, I counts projects, J counts examples and K indicates the iteration limit. R, S and W denote random, similarity and weighted similarity. SWAP records both presentation orders. See [workbook fields](../docs/EXPERIMENT.md) for the distinction between a pair and a judgment.

## Reading the tables

Start with [article inference](analysis/article_inference.csv) for the 164 tests and [position inference](analysis/ab_position_inference.csv) for the separate order diagnostic. Win shares use decided pairs. The position analysis includes discordant pairs. Rankings are descriptive.

[Analysis](analysis/) contains 13 reference tables. [Descriptive statistics](descriptive_statistics/) contains four grade summaries and effect-size tables from a separate notebook requiring private inputs. Compare new analysis outputs under `runs/local/analysis/` with the saved tables by filename. See [run instructions](../scripts/README.md).
