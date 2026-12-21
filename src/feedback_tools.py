# --- feedback_tools.py ---
# Author: Nadav Yedid
# Project: Automated Feedback System for Student Notebooks
# Description: Utility functions for loading, analyzing, and generating experiment-safe artifacts.
# NOTE: Notebook metadata is JSON-only (no text).

from __future__ import annotations

import ast
import json
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import nbformat
import pandas as pd


# =========================
# ✅ Column configuration
# =========================

RUBRIC_COLS = [
    "חלק_א_טכני_15_נק",
    "איכות_התובנות",
    "איכות_התובנות_30_נק",
    "איכות_האיורים",
    "איכות_האיורים_25_נק",
    "עניין_סיפוריות_ויצירתיות",
    "עניין_סיפוריות_ויצירתיות_20_נק",
    "משוב_עמיתים_5_נק",
    "נוכחות_ומשוב_לאחרים_5_נק",
    "final_grade",
    "num_peer_comments",
    "num_unique_comments",
    "avg_comment_length",
]


# =========================
# ✅ Helpers
# =========================

def _safe_to_text(x: Any) -> str:
    if x is None:
        return ""
    if isinstance(x, float) and pd.isna(x):
        return ""
    s = str(x)
    return s.strip()


def load_notebook(notebook_path: Path | str) -> nbformat.NotebookNode:
    """Loads a Jupyter notebook from the given path."""
    notebook_path = str(notebook_path)
    from study_paths import read_project_notebook
    return read_project_notebook(notebook_path)


# =========================
# ✅ Notebook Analysis (JSON-only)
# =========================

def count_graphs(notebook: nbformat.NotebookNode) -> int:
    """Counts graph-related calls in code cells."""
    graph_keywords = ["plt.", "sns.", "px.", "go."]
    return sum(
        1
        for cell in notebook.cells
        if cell.get("cell_type") == "code"
        and any(k in (cell.get("source") or "") for k in graph_keywords)
    )


def detect_libraries(notebook: nbformat.NotebookNode) -> List[str]:
    """
    Detects imported libraries in code cells.

    IMPORTANT:
    - Returns a sorted list for deterministic ordering (critical for similarity).
    """
    libraries = set()
    for cell in notebook.cells:
        if cell.get("cell_type") != "code":
            continue
        src = cell.get("source") or ""
        matches = re.findall(r"(?m)^\s*import\s+(\w+)|^\s*from\s+(\w+)", src)
        for m in matches:
            lib = m[0] or m[1]
            if lib:
                libraries.add(lib)
    return sorted(list(libraries))


def analyze_markdown(notebook: nbformat.NotebookNode) -> Tuple[int, float]:
    """Counts markdown cells and calculates average markdown length (words)."""
    md_cells = []
    for c in notebook.cells:
        if c.get("cell_type") == "markdown":
            md_cells.append(c.get("source") or "")
    if not md_cells:
        return 0, 0.0
    avg = sum(len(s.split()) for s in md_cells) / len(md_cells)
    return len(md_cells), float(avg)


def count_code_cells(notebook: nbformat.NotebookNode) -> Tuple[int, int]:
    """
    Counts:
    - number of code cells
    - number of comment lines (approx) by counting '#' occurrences

    NOTE:
    - Kept for backward compatibility, but we no longer use num_code_comments
      (it over-counts and overlaps with comment_lines_est).
    """
    code_cells = [c for c in notebook.cells if c.get("cell_type") == "code"]
    num_code_cells = len(code_cells)
    num_code_comments = sum((c.get("source") or "").count("#") for c in code_cells)
    return num_code_cells, num_code_comments


#def check_model_used(notebook: nbformat.NotebookNode) -> bool:
#    """Checks whether an ML model is used (fit/predict or known model classes)."""
#    keywords = [
#        "fit(",
#        "predict(",
#        "DecisionTree",
#        "RandomForest",
#        "LogisticRegression",
#        "XGB",
#        "CatBoost",
#        "LGBM",
#        "train_test_split",
#        "cross_val",
#    ]
#    return any(
#        c.get("cell_type") == "code" and any(k in (c.get("source") or "") for k in keywords)
#        for c in notebook.cells
#    )


def check_images_in_notebook(notebook: nbformat.NotebookNode) -> bool:
    """Checks if images appear in markdown or code."""
    md_keys = ["![](", "<img", ".png", ".jpg", ".jpeg", "image"]
    code_keys = ["Image.open(", "imshow(", "plt.imshow", "PIL.Image"]
    has_md = any(
        c.get("cell_type") == "markdown" and any(k in (c.get("source") or "") for k in md_keys)
        for c in notebook.cells
    )
    has_code = any(
        c.get("cell_type") == "code" and any(k in (c.get("source") or "") for k in code_keys)
        for c in notebook.cells
    )
    return bool(has_md or has_code)


def check_table_of_contents(notebook: nbformat.NotebookNode) -> bool:
    """Heuristic check for a manual table of contents."""
    keys = ["1)", "2)", "3)", "4)", "5)", "6)", "7)"]
    return any(
        c.get("cell_type") == "markdown" and any(k in (c.get("source") or "") for k in keys)
        for c in notebook.cells
    )


def check_dataset_link(notebook: nbformat.NotebookNode) -> bool:
    """Looks for dataset references (Kaggle/Drive/etc.)."""
    keys = ["kaggle", "dataset", "google drive", "drive.google", "data source", "github.com"]
    return any(
        c.get("cell_type") == "markdown"
        and any(k in (c.get("source") or "").lower() for k in keys)
        for c in notebook.cells
    )


def check_conclusions_in_notebook(notebook: nbformat.NotebookNode) -> bool:
    """Checks for conclusion-like sections in markdown."""
    keys = ["conclusion", "summary", "final thoughts", "key takeaways", "observation", "מסקנות", "סיכום"]
    return any(
        c.get("cell_type") == "markdown"
        and any(k.lower() in (c.get("source") or "").lower() for k in keys)
        for c in notebook.cells
    )


# =========================
# ✅ NEW: Intro-level feature extraction (Year-1 friendly, de-duplicated)
# =========================

def _get_sources(notebook: nbformat.NotebookNode) -> Tuple[List[str], List[str]]:
    """
    Collect raw sources of code and markdown cells.
    Returns (code_sources, markdown_sources).

    This helper is deterministic and ignores outputs.
    """
    code_sources: List[str] = []
    md_sources: List[str] = []
    for c in notebook.cells:
        if c.get("cell_type") == "code":
            code_sources.append(c.get("source") or "")
        elif c.get("cell_type") == "markdown":
            md_sources.append(c.get("source") or "")
    return code_sources, md_sources


def missing_handling_level_from_code(code_sources: List[str]) -> int:
    """
    Compute a single, non-overlapping missing-data handling feature.

    Returns:
      0 = no missing handling found
      1 = missing detection only (isna/isnull)
      2 = dropna used
      3 = fillna used
      4 = fillna used with explicit strategy (mean/median/mode/most_frequent)

    This consolidates multiple overlapping indicators into a single interpretable signal.
    """
    code_all = "\n".join(code_sources).lower()

    has_detect = ("isna(" in code_all) or ("isnull(" in code_all)
    has_drop = "dropna(" in code_all
    has_fill = "fillna(" in code_all

    if not (has_detect or has_drop or has_fill):
        return 0

    if has_fill:
        strategy_keywords = ["median", "mean", "mode", "most_frequent"]
        if any(k in code_all for k in strategy_keywords):
            return 4
        return 3

    if has_drop:
        return 2

    return 1


def analyze_intro_level_features(notebook: nbformat.NotebookNode) -> Dict[str, Any]:
    """
    Extract beginner-friendly (intro-level) features from a notebook, with minimal redundancy.

    Focus:
      - Notebook structure & readability
      - Basic data loading (read_csv/read_excel)
      - Basic EDA flags + one consolidated score (eda_activity_score)
      - Consolidated missing-data handling (missing_handling_level)
      - Basic cleaning signals (duplicates/type casting/rename)
      - Basic visualization TYPE flags (hist/scatter/boxplot/bar) + a single graph_count from main meta
      - Better code documentation signal (comment_lines_est)
      - Basic markdown formatting (headers/bullets/intro)

    Notes:
      - No advanced ML assumptions (Year-1 course).
      - Deterministic and JSON-safe.
    """
    code_sources, md_sources = _get_sources(notebook)
    code_all = "\n".join(code_sources).lower()
    md_all = "\n".join(md_sources).lower()

    # --- structure ---
    num_code = sum(1 for c in notebook.cells if c.get("cell_type") == "code")
    num_md = sum(1 for c in notebook.cells if c.get("cell_type") == "markdown")
    num_total = num_code + num_md
    md_code_ratio = (num_md / num_code) if num_code > 0 else float(num_md)

    # markdown headers count
    num_md_headers = sum(
        1
        for s in md_sources
        for line in (s or "").splitlines()
        if line.strip().startswith("#")
    )

    # estimate number of sections by header lines (rough)
    num_sections_est = num_md_headers

    # simple introduction detection (very basic)
    intro_keys = ["introduction", "overview", "goal", "objective", "מטרה", "רקע", "מבוא"]
    has_introduction = any(k in md_all for k in intro_keys)

    # markdown bullets
    has_md_bullets = any(
        line.strip().startswith(("-", "*", "•"))
        for s in md_sources
        for line in (s or "").splitlines()
    )

    # --- code length stats ---
    code_line_counts = [len((s or "").splitlines()) for s in code_sources] or [0]
    avg_code_lines = float(sum(code_line_counts) / len(code_line_counts))
    max_code_lines = int(max(code_line_counts))

    code_total_lines = sum(len((s or "").splitlines()) for s in code_sources)
    code_nonempty_lines = sum(
        1
        for s in code_sources
        for ln in (s or "").splitlines()
        if ln.strip()
    )

    # --- data loading ---
    has_read_csv = "read_csv" in code_all
    has_read_excel = "read_excel" in code_all
    num_data_load_calls = code_all.count("read_csv") + code_all.count("read_excel") + code_all.count("read_parquet")

    # --- basic EDA flags + one consolidated score ---
    eda_flags = {
        "has_head": ".head(" in code_all,
        "has_tail": ".tail(" in code_all,
        "has_describe": ".describe(" in code_all,
        "has_info": ".info(" in code_all,
        "has_value_counts": "value_counts(" in code_all,
        "has_groupby": "groupby(" in code_all,
    }
    eda_activity_score = int(sum(1 for v in eda_flags.values() if v))

    # --- consolidated missing-data handling ---
    missing_handling_level = int(missing_handling_level_from_code(code_sources))

    # --- basic cleaning (non-missing) ---
    has_duplicates = "drop_duplicates(" in code_all or "duplicated(" in code_all
    has_type_cast = "astype(" in code_all or "to_datetime(" in code_all
    has_rename = "rename(" in code_all

    # --- visualization TYPE flags (do not duplicate graph_count) ---
    has_hist = "hist(" in code_all
    has_scatter = "scatter(" in code_all
    has_boxplot = "boxplot(" in code_all
    has_bar = "bar(" in code_all

    # --- code comments (better than counting '#') ---
    comment_lines_est = 0
    for s in code_sources:
        for line in (s or "").splitlines():
            if line.strip().startswith("#"):
                comment_lines_est += 1

    return {
        "num_total_cells": int(num_total),
        "markdown_to_code_ratio": float(md_code_ratio),
        "num_markdown_headers": int(num_md_headers),
        "num_sections_est": int(num_sections_est),
        "has_introduction": bool(has_introduction),
        "has_markdown_bullets": bool(has_md_bullets),

        "avg_code_cell_length_lines": float(avg_code_lines),
        "max_code_cell_length_lines": int(max_code_lines),
        "code_total_lines": int(code_total_lines),
        "code_nonempty_lines": int(code_nonempty_lines),

        "has_read_csv": bool(has_read_csv),
        "has_read_excel": bool(has_read_excel),
        "num_data_load_calls": int(num_data_load_calls),

        **eda_flags,
        "eda_activity_score": int(eda_activity_score),

        "missing_handling_level": int(missing_handling_level),

        "has_duplicates_handling": bool(has_duplicates),
        "has_type_casting": bool(has_type_cast),
        "has_rename_columns": bool(has_rename),

        "has_hist": bool(has_hist),
        "has_scatter": bool(has_scatter),
        "has_boxplot": bool(has_boxplot),
        "has_bar": bool(has_bar),

        "comment_lines_est": int(comment_lines_est),
    }


#******************************************************************************


def analyze_notebook(notebook: nbformat.NotebookNode) -> Dict[str, Any]:
    """
    Returns a stable, deterministic feature dict for similarity / metadata.

    IMPORTANT:
    - Keep keys consistent across all notebooks.
    - Libraries returned sorted for determinism.
    - Includes both:
        • libraries (list)
        • num_libraries (scalar count)
      to support both similarity and feature importance analysis.
    """
    num_md, avg_md_len = analyze_markdown(notebook)
    num_code_cells, _num_code_comments_unused = count_code_cells(notebook)

    # detect libraries once (avoid duplicate calls and ensure consistency)
    libs = detect_libraries(notebook)

    meta: Dict[str, Any] = {
        # core counts
        "graph_count": int(count_graphs(notebook)),
        "num_markdown": int(num_md),
        "avg_markdown_length": float(avg_md_len),
        "num_code_cells": int(num_code_cells),

        # libraries (list + scalar)
        "libraries": libs,
        "num_libraries": int(len(libs)),

        # boolean flags
#        "model_used": bool(check_model_used(notebook)),
        "images_used": bool(check_images_in_notebook(notebook)),
        "conclusions_included": bool(check_conclusions_in_notebook(notebook)),
        "table_of_contents_included": bool(check_table_of_contents(notebook)),
        "dataset_link_included": bool(check_dataset_link(notebook)),
    }

    # add intro-level features (EDA, cleaning, structure, documentation, etc.)
    meta.update(analyze_intro_level_features(notebook))

    return meta


#******************************************************************************


def notebook_metadata_to_json(metadata: Dict[str, Any]) -> str:
    """
    Serialize metadata dict into deterministic JSON.
    - sort_keys=True ensures stable key order
    - ensure_ascii=False keeps Hebrew readable if ever present
    """
    return json.dumps(metadata, ensure_ascii=False, sort_keys=True)


# =========================
# ✅ Experiment-safe builders (no leakage)
# =========================


def extract_rubric_scores(project_feedback_row: pd.Series) -> Dict[str, Any]:
    """
    Collect numeric rubric components and the final grade into a dictionary.
    Keeps original numbers as-is.
    """
    mapping = {
        "חלק_א_טכני_15_נק": "technical_15",
        "איכות_התובנות_30_נק": "insights_30",
        "איכות_האיורים_25_נק": "visualization_25",
        "עניין_סיפוריות_ויצירתיות_20_נק": "storytelling_20",
        "משוב_עמיתים_5_נק": "peer_feedback_5",
        "נוכחות_ומשוב_לאחרים_5_נק": "attendance_5",
        "final_grade": "final_grade_100",
    }

    rubric_scores: Dict[str, Any] = {}
    for src_col, new_key in mapping.items():
        val = project_feedback_row.get(src_col, None)
        if hasattr(val, "item"):
            val = val.item()
        rubric_scores[new_key] = val

    return rubric_scores


# You can still keep this, but now it's efficient if you pass feedback_df (avoids re-reading CSV each call).
