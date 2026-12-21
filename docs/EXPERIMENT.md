# Experiment and output fields

## Models used in the study

The [feedback generator](../notebooks/04_feedback_generation/Feedback_Generator.ipynb) runs the two in-loop evaluations sequentially. The blinded A/B judge compares feedback texts after generation.

| Stage | Model |
| --- | --- |
| Feedback generation | `gpt-5.6-luna` |
| Feedback length adjustment | `gpt-5.6-terra` |
| Pedagogical evaluation | `gpt-4.1-mini` |
| Notebook-alignment evaluation | `gpt-4.1-mini` |
| Revision guideline generation | `gpt-4.1-mini` |
| Cumulative memory update | `gpt-4.1-mini` |
| [Within-condition A/B evaluation](../notebooks/05_pairwise_evaluation/Pairwise_AB_By_K.ipynb) | `gpt-6-luna` |
| [Cross-condition A/B evaluation](../notebooks/05_pairwise_evaluation/Pairwise_AB_Cross_Condition.ipynb) | `gpt-6-luna` |

## Experimental parameters

| Parameter | Value |
| --- | --- |
| Student projects | 283 across 9 academic semesters |
| Target population | 129 projects in Cluster 2 |
| Zero-shot targets | 60 projects |
| Few-shot and cross-condition targets | First 30 projects in the Zero-shot target order |
| Examples per target (J) | 0 for Zero-shot, 2 or 8 for Few-shot |
| Few-shot selection methods | Random, similarity and weighted similarity |
| Maximum iterations (K) | 10 per chain |
| Early stopping | Both evaluators score the feedback at least 98/100 in the same iteration |
| Target feedback length | 1,000 words |
| Length adjustment | Applied below 950 or above 1,100 words |
| Generation and A/B position seeds | `RUN_SEED=42`, `POSITION_SEED=42` |
| Previous feedback | Included from iteration 2 onward without the score line |
| Cumulative memory | Enabled |
| A/B presentation order | Randomized first order, then reversed for each non-identical pair |

All 240 chains reached ten iterations. The [cohort manifest](../manifests/cohorts.json) records the target order without individual grades. See the [execution guide](REPRODUCING.md) for separate Zero-shot and Few-shot settings.

## Generation workbook

Each row is a project-condition-iteration. Fields identify the experiment, target, method, example count, and iteration. `Original_Prompt`, `Previous_Feedback`, `Previous_Memory`, planning fields, `Generated_Feedback`, evaluator assessments, strengths/problems, updated memory, repair counts, token counts, and stop status record the available process information. Not every failed intermediate API response is retained.

Historical prompt labels such as `Human Reference Feedback` are retained for fidelity. The released Few-shot bank contains LLM feedback selected from Zero-shot outputs, not human reference feedback. The public bank omits individual grade and rubric columns; these are not needed by the generator's example selector.

## Pairwise workbooks

A pair is two feedback texts for one project. A judgment is one presentation in a particular A/B order. Each pair is presented in both orders. A pair is decided when the same feedback wins both presentations; otherwise it is discordant. Review 1 and Review 2 fields preserve each order, choice, explanation, status, and usage. Identical texts do not trigger model judging.

Within-condition pairs use `K_Earlier` and `K_Later`. Cross-condition pairs use `Condition_1_*`, `Condition_2_*`, and the common K. Identifiers are validated against the private historical datasets when constructing new comparisons. These datasets are not required when analyzing saved judgments.

## Summaries

Win share is wins divided by wins plus losses among decided pairs. Mean project-level shares weight valid projects equally. Combined iteration curves weight valid project-condition shares equally while resampling and sign assignments keep each project's contributions together. Pooled summaries weight decided comparisons equally.

Longer-feedback diagnostics use individual judgments, include both orders and discordant pairs, and exclude equal-length texts. Presentation-position analysis pools all 34,200 individual judgments.

The analysis notebook implements the recorded bootstrap, sign-flip, and Holm procedures. Pooled cross-condition rankings are descriptive. See its code and exported inference tables for exact family definitions and resampling parameters.
