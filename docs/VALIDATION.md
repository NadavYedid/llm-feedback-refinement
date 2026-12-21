# Release validation

The public analysis uses the five saved workbooks. Run the commands in the README from the repository root with Python 3.12. For a private checkout, also run `python scripts/preflight.py --private`. The file manifests record the byte length and SHA-256 of each tracked file except the manifest itself. The private project manifest also records the hash of each decompressed notebook.

## Public results

The offline run checked 600 and 1,800 generation rows and 2,700, 8,100 and 6,300 comparison rows. The 30 shared targets matched across the three relevant workbooks and the first 30 Zero-shot targets. The run produced 13 aggregate CSV files and 21 numbered figures. The historical PNGs remain the reference images. Rendering can vary with fonts and plotting libraries.

The inference table covers 162 tests across six Holm families. The position diagnostic is separate. It pools 34,200 judgments, using 19,999 bootstrap resamples and 99,999 sign assignments. The main inference families use 9,999 resamples and 9,999 sign assignments. See the analysis notebook for the calculation of each estimate.

## Rebuilding upstream inputs

The historical datasets and feature weights define the experiment. An independent rebuild matched the semester assignments, grouping metrics, descriptive summaries, selected models and the 60-row example bank. The Cluster 2 permutation-importance rerun shared 29 of the 30 published features. The maximum absolute mean-importance difference over the common features was 0.00230. The saved table includes `num_data_load_calls` where the new run includes `conclusions_included`. Keep the saved weights for historical replay. Using regenerated weights can change example selection.

Raw preparation matched the 283 project identities and relative paths. Five grade records had no notebook in that population. The notebook reads the anonymized submissions and constructs numeric rubric fields. It leaves historical human comment fields empty. Metadata differed for 239 projects, mostly in markdown length. Two recalculated final grades differed from the historical values. The frozen datasets retain the original measurements. Use a fresh output directory for new preparation.

The offline checks exercised generation and judging setup without submitting requests. Live calls require a personal key and access to the configured models.
