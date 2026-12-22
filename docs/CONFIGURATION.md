# Configuration

The public code locates its own repository from the notebook's working directory. If needed, set `THESIS_CODE_ROOT` to the public repository root before running the first notebook cell.

Copy `config/paths.example.json` to `config/paths.local.json` for local settings. Relative paths in this file are resolved against the public repository root. This local file is ignored by Git. Environment variables take precedence over its values.

| Environment variable | Purpose |
| --- | --- |
| `THESIS_DATA_ROOT` | Local private repository root |
| `THESIS_OUTPUT_ROOT` | A separate directory for this run's outputs and checkpoints |
| `THESIS_DATASETS_ROOT` | Optional alternative prepared datasets directory |
| `THESIS_GROUPING_ROOT` | Optional alternative semester-grouping inputs |
| `THESIS_FEATURE_ROOT` | Optional alternative feature-importance inputs |
| `THESIS_EXAMPLE_BANK` | Optional alternative example-bank CSV |
| `THESIS_ZS_GENERATION_FILE` | Optional alternative Zero-shot generation workbook |
| `THESIS_FS_GENERATION_FILE` | Optional alternative Few-shot generation workbook |
| `THESIS_ZS_AB_FILE` | Optional alternative Zero-shot A/B workbook |
| `THESIS_FS_AB_FILE` | Optional alternative Few-shot A/B workbook |
| `THESIS_CROSS_AB_FILE` | Optional alternative cross-condition A/B workbook |
| `OPENAI_API_KEY` | Your own key, only for live model calls |

The default saved workbooks are listed in `config/result_files.json`. Public analysis uses only these public inputs.

## Project paths

Dataset and bank records store private-repository-relative paths, for example:

```text
projects/notebooks_spring_2024/28_Video application.ipynb
```

The reader joins the path to `THESIS_DATA_ROOT`, reads the notebook text, and places the required content in the model prompt. The model does not fetch a GitHub or Drive link.

Two large notebooks are stored as `.ipynb.gz` to stay below GitHub's per-file size limit. The reader automatically accepts the compressed counterpart of a logical `.ipynb` path. Compression is lossless and checked against the original-byte hash in the private project manifest. Student code is never executed by this loader.

## Keeping Colab outputs

The notebooks resolve paths from local repository checkouts. Set `THESIS_CODE_ROOT` to the public checkout if the runtime starts elsewhere. For private stages, keep the data checkout beside the public checkout or set `THESIS_DATA_ROOT`. Configure paths before the first setup cell imports `study_paths`. Restart the kernel after changing settings.

Colab runtime storage is temporary. For a long run, make an authorized persistent directory available to the runtime first. Set `THESIS_OUTPUT_ROOT` to its absolute path in a separate setup cell. Confirm that it is writable and persists across sessions. Reconnect it before resuming with the same settings. Otherwise, copy outputs and checkpoints to persistent storage before ending the session. Keep private records and checkpoints out of the public repository. Colab Secrets supplies credentials independently of file storage.

## Outputs and credentials

Use a different `THESIS_OUTPUT_ROOT` for an independent experiment. Reuse the same one only when intentionally resuming its checkpoints. Historical public and private inputs remain read only.

Keep API keys in Colab Secrets or environment variables. Keep GitHub credentials in GitHub's normal authentication mechanism. Do not add either credential to JSON, notebook source, notebook output, or a URL committed to Git.
