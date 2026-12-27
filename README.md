# Iterative Prompt Refinement for LLM-Generated Feedback on Data Science Projects

Research code and saved results for Nadav David Yedid's MSc thesis. The study examines refinement iterations, example counts, and example-selection methods for feedback on student Jupyter notebooks.

## Folder guides

[Notebooks](notebooks/README.md) · [Data](data/README.md) · [Results](results/README.md) · [Figures](figures/README.md) · [Scripts](scripts/README.md) · [Experiment](docs/EXPERIMENT.md) · [Validation](docs/VALIDATION.md)

## What can be reproduced

- **Public access:** reanalyze the saved feedback and A/B judgments and regenerate the statistical tables and all 22 article/appendix figures. No API key or private project access is needed.
- **Authorized private access:** inspect the project notebooks and grade-derived datasets, validate example selection, and run generation or judging with your own API key.
- **Optional raw preparation:** rebuild metadata and grade tables into a new output directory. The default experiment uses the frozen historical datasets supplied privately.

The saved experiment contains 600 Zero-shot feedback records, 1,800 Few-shot records, 2,700 Zero-shot A/B pairs, 8,100 Few-shot A/B pairs, and 6,300 cross-condition A/B pairs. Each pair was presented twice, giving 34,200 individual judgments.

[Figure 10](figures/main/10_Baseline_Pooled_Win_Share.png) compares Zero-shot and J=2 Similarity separately with a simple iterative baseline. This exploratory analysis uses [600 additional matched pairs](results/pairwise_evaluation/Simple_Baseline_Pairs.csv) with 1,200 judgments. The mean project-level win shares were 67.3% and 72.7%, respectively. See the [reproduction guide](docs/REPRODUCING.md) for details.
The [baseline workbook](results/feedback_generation/simple_baseline/Simple_Baseline_Feedback.xlsx) contains all 300 accepted responses. See the [baseline workflow](docs/REPRODUCING.md#generating-and-judging-baseline-feedback) for generation, judging and input requirements.

## Quick start: public analysis

Use Python 3.12 in a virtual environment, Jupyter, or Google Colab.

```bash
git clone https://github.com/NadavYedid/llm-feedback-refinement.git
cd llm-feedback-refinement
python -m pip install -r requirements.txt
python scripts/preflight.py
python -m unittest discover -s tests -v
python scripts/run_analysis.py
```

Outputs are written to `runs/local/`, which is excluded from Git. The saved inputs in `data/`, `results/`, and `figures/` are not overwritten.

In Colab, clone the public repository, change the current directory to its root with `%cd`, and run `%pip install -r requirements.txt`. The notebooks do not mount the author's Drive. Open a notebook in its folder or run it using Jupyter from the cloned repository.

## Private data

Project notebooks and grades require the owner's authorization. The companion repository is:

`https://github.com/NadavYedid/llm-feedback-refinement-data`

Clone it next to this repository using your own authorized GitHub account. Never put a GitHub token into a notebook or clone URL committed to Git.

```text
parent/
  llm-feedback-refinement/
  llm-feedback-refinement-data/
```

Alternatively, set `THESIS_DATA_ROOT` or copy `config/paths.example.json` to `config/paths.local.json` and edit it. See [configuration](docs/CONFIGURATION.md).

## Your API key and charges

**No author API key is included. Anyone generating or judging new feedback must provide their own key and pay their own API charges.**

In Colab, create a secret named `OPENAI_API_KEY` and allow the notebook to access it. Locally, set the `OPENAI_API_KEY` environment variable before opening the generation or A/B notebook. Do not type your key into source code, a Markdown cell, or a committed configuration file.

Public analysis and tests do not require a key and do not make paid API calls. Live model availability and account access must be verified by the person running a new experiment. New LLM outputs are not guaranteed to be byte-identical to the saved outputs.

## Repository layout

| Directory | Contents |
| --- | --- |
| `notebooks/` | Eleven research notebooks, grouped by stage |
| `src/` | Shared preprocessing, notebook-reading, and portable-path helpers |
| `config/` | Example paths, historical result filenames, and figure titles |
| `data/` | Public example bank, semester grouping, and feature weights |
| `results/` | Six feedback and evaluation workbooks, baseline judgments and analysis tables |
| `figures/` | Eight main figures and fourteen appendix figures |
| `docs/` | Execution, configuration, experiment, and field documentation |
| `scripts/` | Preflight and public-analysis entry points |
| `tests/` | Checks that run without an API key |
| `manifests/` | File checksums and public cohort identifiers |

Read [the execution guide](docs/REPRODUCING.md) before starting a new experiment. Notebook folder numbers organize subjects; they are not a simple top-to-bottom execution order because the Few-shot bank depends on the completed Zero-shot experiment.

## License and citation

- Original software, including scripts, code cells, tests and inline code comments, is available under the [MIT License](LICENSE).
- Original research documentation, explanatory notebook prose and figures by Nadav David Yedid are available under [Creative Commons Attribution 4.0 International](LICENSE-CC-BY-4.0.txt) ([CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)). Credit Nadav David Yedid, link to this repository and the license, and indicate any changes.
- These grants exclude experimental data, generated feedback, judgments, student materials and third-party content. Existing rights and applicable third-party terms remain in effect. No license is granted here for the separate private repository.

Neither license requires a fee. Both allow commercial reuse subject to their terms. Citation metadata is in [CITATION.cff](CITATION.cff).
