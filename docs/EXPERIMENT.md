# Experiment and output fields

The reported population contains 283 projects. Historical Cluster 2 contains 129 projects. Zero-shot uses 60 targets; Few-shot and cross-condition comparisons use the same first 30 matched targets. The released manifests identify the targets without exposing individual grades.

## Conditions

- Zero-shot: J=0, 60 targets, up to ten iterations.
- Few-shot: J=2 or J=8, three selection methods, 30 targets, up to ten iterations.
- Both in-loop evaluators must meet the configured threshold for early stopping. All reported chains reached ten iterations.
- Evaluators are called sequentially in the recorded implementation.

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
