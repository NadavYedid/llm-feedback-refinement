"""Shared configuration and read-only access to historical study inputs."""
import gzip
import json
import os
import re
import zipfile
from pathlib import Path

PUBLIC_ROOT = Path(__file__).resolve().parents[1]
CONFIG = PUBLIC_ROOT / "config"

def load(name):
    return json.loads((CONFIG / name).read_text(encoding="utf-8-sig"))

settings = load("paths.example.json")
if (CONFIG / "paths.local.json").exists():
    settings.update(load("paths.local.json"))

def path(key, default, env=None):
    value = os.getenv("THESIS_" + (env or key.upper()), settings.get(key, default))
    return (PUBLIC_ROOT / Path(value).expanduser()).resolve()

PRIVATE_ROOT = path("private_root", "../llm-feedback-refinement-data", "DATA_ROOT")
OUTPUT_ROOT = path("output_root", "runs/local")
DATASET_DIR = path("datasets_root", PRIVATE_ROOT / "datasets")
GROUPING_DIR = path("grouping_root", "data/project_grouping")
FEATURE_DIR = path("feature_root", "data/feature_importance")
for protected in (PRIVATE_ROOT, PUBLIC_ROOT/"results", PUBLIC_ROOT/"data", PUBLIC_ROOT/"figures"):
    if OUTPUT_ROOT.is_relative_to(protected.resolve()):
        raise ValueError("Choose a separate output directory")
OUTPUT_ROOT.mkdir(parents=True, exist_ok=True)

def saved_result(key):
    return path(key + "_file", load("result_files.json")[key])

def bank_input():
    return path("example_bank", "data/example_bank/Curated_Bank_C2_ZS_F1_L1.csv")

def resolve_project_path(value):
    p = (PRIVATE_ROOT / Path(value)).resolve()
    if not p.is_relative_to((PRIVATE_ROOT / "projects").resolve()):
        raise ValueError("Project outside the private projects directory")
    if not p.exists() and Path(str(p)+".gz").is_file():
        return Path(str(p)+".gz")
    return p

def read_project_notebook(value):
    import nbformat
    p = resolve_project_path(value)
    with (gzip.open if p.suffix == ".gz" else open)(p, "rt", encoding="utf-8-sig") as f:
        return nbformat.read(f, as_version=4)

EXPORTED_FIGURES = {}
titles = load("figures.json")
def export_figure(fig, title):
    for folder, key, start in [("main","ARTICLE_FIGURES",3),("appendix","APPENDIX_FIGURES",10)]:
        if title in titles[key]:
            stem = re.sub("[^A-Za-z0-9]+","_",title).strip("_")
            if title == 'Mean Project-Level Win Share Against the Simple Iterative Baseline':
                stem = 'Baseline_Pooled_Win_Share'  # Keep the manuscript filename.
            p = OUTPUT_ROOT/"figures"/folder/f"{start+titles[key].index(title)}_{stem}.png"
            p.parent.mkdir(parents=True,exist_ok=True)
            fig.savefig(p, dpi=400 if stem == "Baseline_Pooled_Win_Share" else 100, bbox_inches="tight")
            EXPORTED_FIGURES[title] = p

def export_figures_zip():
    missing = set(sum(titles.values(),[]))-EXPORTED_FIGURES.keys()
    if missing:
        raise ValueError(sorted(missing))
    with zipfile.ZipFile(OUTPUT_ROOT/"figures.zip","w",zipfile.ZIP_DEFLATED) as z:
        for p in EXPORTED_FIGURES.values():
            z.write(p,p.relative_to(OUTPUT_ROOT))

def save_analysis_tables(namespace):
    import pandas as pd
    out = OUTPUT_ROOT/"analysis"
    out.mkdir(exist_ok=True)
    for name, table in namespace.copy().items():
        if isinstance(table,pd.DataFrame) and not name.startswith("_"):
            print("TABLE",name,len(table))
            if name in TABLES:
                table.to_csv(out/(name+".csv"),index=True)

TABLES = set("article_inference review_family_summary ab_position_inference ext_length_inference ext_adjacent ext_adjacent_all ext_prior ext_prior_all ext_direct cross_condition_k_matrix head_to_head condition_ranking score_change_table".split())
