# Release validation

The public analysis uses five saved workbooks and the baseline CSV. Run the commands in the README from the repository root with Python 3.12. For a private checkout, also run `python scripts/preflight.py --private`. The file manifests record the byte length and SHA-256 of each tracked file except the manifest itself. The private project manifest also records the hash of each decompressed notebook.

## Audit scope

On 22 December 2026 the offline audit used public revision `b3cbd9a` and private revision `81bd002`. A fresh Linux environment with Python 3.12.16 installed all 12 pinned requirements and passed `pip check` and six unit tests. A TLS certificate error prevented a fresh Git clone in that environment. The audit used clean copies verified against both GitHub manifests. It covered the saved analysis and upstream data processing without new model requests.

## Public results

The offline run checked 600 and 1,800 generation rows and 2,700, 8,100 and 6,300 comparison rows. The 30 shared targets matched across the three relevant workbooks and the first 30 Zero-shot targets. The run produced 13 aggregate CSV files and 21 numbered figures. All 13 CSVs matched byte for byte. The original 160 DPI export produced larger images. At 100 DPI, now the default, all 21 PNGs matched byte for byte in the audit environment. Fonts and library versions can affect rendering on other systems.

The original inference table covered 162 tests across six Holm families. The position diagnostic is separate. It pools 34,200 judgments, using 19,999 bootstrap resamples and 99,999 sign assignments. The main inference families use 9,999 resamples and 9,999 sign assignments. See the analysis notebook for the calculation of each estimate.

## Rebuilding the inputs

The nine grade tables contained 288 records. Five lacked matching submissions. The rebuild preserved all 283 project identities, their order, the semester assignments and both cluster sizes (154 and 129). It reproduced the four descriptive tables to numerical tolerance (absolute and relative tolerances of 1e-10).

Two Spring 2021 grades in the rebuilt data agreed with the processed grade table and exceeded the corresponding historical unified values by one point. Both were above 100. The descriptive notebook clips grades to [0, 100], which removes this difference from the summaries. The cause of the historical adjustment is unknown. Preparation leaves human feedback and its three comment statistics unavailable. Notebook metadata differed for 239 projects, including 238 differences in average Markdown length.

Both clusters retained their selected classifiers. With regenerated inputs, macro F1 for the Cluster 1 random forest changed from 0.23236 to 0.24088. The Cluster 2 logistic regression retained macro F1 of 0.20510. Re-estimating Cluster 2 permutation importance with frozen data recovered 29 of 30 feature names (maximum absolute difference of 0.00230 among shared mean importances). Using rebuilt data recovered all 30 names with a maximum difference of 0.00473.

## Example selection

The bank reconstructed from saved Zero-shot comparisons and frozen data matched all 60 rows. Replacing the dataset with the rebuilt version preserved the 60 selected texts and project identifiers but changed the metadata of all 60 entries.

Each of 30 targets has an ordered list for each of three methods and two example counts. The same list serves ten iterations. The audit compared these 180 lists with the saved Few-shot selections.

| Target and bank metadata | Feature weights | Exact list matches |
| --- | --- | ---: |
| Historical | Historical | 180/180 |
| Historical | Re-estimated on historical data | 144/180 |
| Rebuilt | Historical | 161/180 |
| Rebuilt | Re-estimated on rebuilt data | 146/180 |

With both inputs rebuilt, 19 lists differed only in order and 15 differed in membership. Random selection matched all 60 lists. Similarity matched 53 of 60, and weighted similarity matched 33 of 60. These comparisons measure selection changes. Their effect on generated feedback and judgments remains untested.

Use the [execution guide](REPRODUCING.md) to choose between the historical inputs and an independent rebuild.

## Simple baseline update (27 December 2026)

The offline replay reproduced the original 21 images and 11 unchanged tables byte for byte. The inference and family summary tables now contain 164 tests in seven families. Figure 10 uses 600 additional pairs and two Holm-adjusted comparisons. The full ZIP contains eight main figures and fourteen appendix figures.
