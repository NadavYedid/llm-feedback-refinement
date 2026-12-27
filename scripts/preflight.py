"""Offline checks for the two release folders. No model client is created."""
import argparse
import gzip
import hashlib
import json
import sys
from pathlib import Path
import pandas as pd
from openpyxl import load_workbook

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from study_paths import PUBLIC_ROOT, PRIVATE_ROOT, DATASET_DIR, bank_input, saved_result

COUNTS = dict(zs_generation=600, fs_generation=1800, zs_ab=2700, fs_ab=8100, cross_ab=6300)

def require(ok, description):
    if not ok:
        raise ValueError(description)

def verify_files(root):
    for entry in json.loads((root/"manifests/files.json").read_text(encoding="utf-8")):
        p = root / entry["path"]
        with p.open("rb") as f:
            digest = hashlib.file_digest(f, "sha256").hexdigest()
        require(p.stat().st_size == entry["size"] and digest == entry["sha256"], p)

def check_public():
    for key, n in COUNTS.items():
        wb = load_workbook(saved_result(key), read_only=True)
        try:
            require(wb.worksheets[0].max_row == n+1, key)
        finally:
            wb.close()
    baseline = pd.read_csv(saved_result("baseline_pairs"))
    require(baseline.groupby("Condition_1_ID").size().to_dict() == {"ZS":300, "FS_J2_S":300}
            and len(baseline) == 600 and not baseline.duplicated(["Condition_1_ID","I","K"]).any()
            and baseline.Pair_Status.eq("COMPLETED").all(), "baseline grid")
    bank = pd.read_csv(bank_input())
    require(len(bank) == bank.notebook_path.nunique() == 60, "example bank")
    require(set(bank) == set("project_id semester notebook_file notebook_path notebook_metadata reference_feedback".split()), "bank schema")
    require(all(p.startswith("projects/") and ".." not in Path(p).parts for p in bank.notebook_path), "relative project paths")
    for folder, ids in [("main",range(3,11)),("appendix",range(10,24))]:
        require(sorted(int(p.name.split("_")[0]) for p in (PUBLIC_ROOT/"figures"/folder).glob("*.png")) == list(ids), folder)

def check_private():
    records = json.loads((PRIVATE_ROOT/"manifests/projects.json").read_text(encoding="utf-8"))
    paths = {r["notebook_path"] for r in records}
    data = pd.read_csv(DATASET_DIR/"Unified_Projects_Dataset.csv")
    require(len(records)==len(paths)==len(data)==283 and set(data.notebook_path)==paths,"population")
    for r in records:
        p = PRIVATE_ROOT / r["stored_path"]
        with (gzip.open if p.suffix == ".gz" else open)(p,"rb") as f:
            require(hashlib.file_digest(f,"sha256").hexdigest()==r["sha256_original"],p)
    require(set(pd.read_csv(bank_input()).notebook_path)<=paths,"bank linkage")
    matched = [p for csv in (PRIVATE_ROOT/"grades/processed").glob("*/*.csv") for p in pd.read_csv(csv).notebook_path.dropna()]
    require(len(matched)==len(paths) and set(matched)==paths,"grade table paths")

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--private",action="store_true")
    args = parser.parse_args()
    verify_files(PUBLIC_ROOT)
    check_public()
    if args.private:
        verify_files(PRIVATE_ROOT)
        check_private()
    print("All requested checks passed.")
