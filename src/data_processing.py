# --- data_processing.py ---
import pandas as pd
import re
import os
import numpy as np


def clean_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """
    Standardizes column names:
    - strip
    - lowercase
    - spaces -> underscores
    - remove colons
    - remove non-word chars (keeps Hebrew/English letters, digits, underscore)
    """
    df.columns = (
        df.columns
        .astype(str)
        .str.strip()
        .str.lower()
        .str.replace(" ", "_")
        .str.replace(":", "")
        .str.replace(r"[^\w_]", "", regex=True)
    )
    # drop excel unnamed columns if exist
    df = df.loc[:, ~df.columns.astype(str).str.startswith("unnamed_")]
    return df


def _to_numeric(s: pd.Series) -> pd.Series:
    return pd.to_numeric(s, errors="coerce")


#******************************************************************************


def harmonize_schema(df: pd.DataFrame) -> pd.DataFrame:
    """
    Unifies multiple semester schemas into a canonical column set.
    Must be called AFTER clean_column_names().

    Canonical outputs ensured here:
      - מספר_פרויקט (Int64)
      - final_grade (numeric when possible)
      - rubric-related canonical columns (created when possible, else NaN)
    """
    def _to_numeric(s: pd.Series) -> pd.Series:
        return pd.to_numeric(s, errors="coerce")

    def _find_col_contains(*parts: str) -> str | None:
        """Find first column name that contains ALL given substrings."""
        for c in df.columns:
            if all(p in c for p in parts):
                return c
        return None

    rename_map: dict[str, str] = {}

    # -----------------------
    # 1) Project id -> מספר_פרויקט
    # -----------------------
    if "מספר_פרויקט" not in df.columns:
        if "project_number" in df.columns:
            rename_map["project_number"] = "מספר_פרויקט"
        elif "project_id" in df.columns:               # Summer 2022
            rename_map["project_id"] = "מספר_פרויקט"
        elif "מספר_קבוצה" in df.columns:               # Spring 2024+
            rename_map["מספר_קבוצה"] = "מספר_פרויקט"
        else:
            alt = (
                _find_col_contains("מספר", "פרויקט")
                or _find_col_contains("מספר", "קבוצה")
                or _find_col_contains("project", "id")
                or _find_col_contains("project", "number")
            )
            if alt:
                rename_map[alt] = "מספר_פרויקט"

    # Apply renames
    if rename_map:
        df = df.rename(columns=rename_map)

    # Hard fail if still missing project id
    if "מספר_פרויקט" not in df.columns:
        raise KeyError(f"Missing project id column after harmonization. Columns: {list(df.columns)}")

    # -----------------------
    # 5) Normalize project id type
    # -----------------------
    df["מספר_פרויקט"] = _to_numeric(df["מספר_פרויקט"]).astype("Int64")

    # -----------------------
    # 6) final_grade (numeric)
    # -----------------------
    if "final_grade" not in df.columns:
        # candidates across semesters:
        cand = None
        for c in [
            "final_grade",           # su_22 already
            "grade",                 # su_21
            "סהכ",                   # sp_21
            "סך_הכל_של_הקורס_מספרי"  # su_21 possible
        ]:
            if c in df.columns:
                cand = c
                break
        if cand is None:
            cand = _find_col_contains("final", "grade") or _find_col_contains("grade")
        df["final_grade"] = _to_numeric(df[cand]) if cand and cand in df.columns else np.nan
    else:
        df["final_grade"] = _to_numeric(df["final_grade"])

    # -----------------------
    # 7) Rubric mappings (keep compatible with old semesters)
    # -----------------------

    # (A) Build חלק_א_טכני_15_נק from stage-A components if missing
    if "חלק_א_טכני_15_נק" not in df.columns:
        part_cols = []

        # 2023 variants ("5 נק")
        c1 = _find_col_contains("הגשה_חלק_א", "5", "נק") or _find_col_contains("הגשה_חלק_א5_נק")
        c2 = _find_col_contains("טכני", "5", "נק") or _find_col_contains("טכני_5_נק")

        # 2024 variants (still include "5")
        c1 = c1 or _find_col_contains("חלק_א", "5") or _find_col_contains("הגשה", "חלק_א", "5")
        c2 = c2 or _find_col_contains("טכני", "5")

        # 2025 Spring variants: (0-5)
        c1 = c1 or _find_col_contains("הגשת", "שלב", "א", "05") or _find_col_contains("הגשת", "שלב", "א", "0-5")
        c2 = c2 or _find_col_contains("טכני", "05") or _find_col_contains("טכני", "0-5")

        # 2025 Winter variant: "שליטה בהצגה (0-5)"
        c1 = c1 or _find_col_contains("שליטה", "בהצגה", "05") or _find_col_contains("שליטה", "בהצגה", "0-5")

        if c1 and c1 in df.columns:
            part_cols.append(_to_numeric(df[c1]))
        if c2 and c2 in df.columns:
            part_cols.append(_to_numeric(df[c2]))

        if part_cols:
            raw_sum = sum(part_cols)  # 0..10
            df["חלק_א_טכני_15_נק"] = raw_sum * (15.0 / 10.0)
        else:
            df["חלק_א_טכני_15_נק"] = np.nan

    # (B) Map 1-10 rubric to canonical fields
    def _ensure_quality_1_10(canonical: str):
        if canonical not in df.columns or df[canonical].isna().all():
            c = (
                _find_col_contains(canonical, "110")
                or _find_col_contains(canonical, "1_10")
                or _find_col_contains(canonical, "10")
            )
            if c and c in df.columns:
                df[canonical] = _to_numeric(df[c])
            else:
                base = canonical.replace("איכות_", "")
                alt = _find_col_contains(base, "10") or _find_col_contains(base, "110")
                df[canonical] = _to_numeric(df[alt]) if alt and alt in df.columns else np.nan

    _ensure_quality_1_10("איכות_התובנות")
    _ensure_quality_1_10("איכות_האיורים")
    _ensure_quality_1_10("עניין_סיפוריות_ויצירתיות")

    # (C) Points-based rubric columns
    if "משוב_עמיתים_5_נק" not in df.columns:
        alt = _find_col_contains("משוב_עמיתים", "5") or _find_col_contains("עמיתים", "5")
        if alt and alt in df.columns:
            df["משוב_עמיתים_5_נק"] = _to_numeric(df[alt])

    if "נוכחות_ומשוב_לאחרים_5_נק" not in df.columns:
        alt = _find_col_contains("נוכחות", "משוב", "5") or _find_col_contains("נוכחות", "5")
        if alt and alt in df.columns:
            df["נוכחות_ומשוב_לאחרים_5_נק"] = _to_numeric(df[alt])

    if "איכות_התובנות_30_נק" not in df.columns:
        alt = _find_col_contains("איכות_התובנות", "30")
        if alt and alt in df.columns:
            df["איכות_התובנות_30_נק"] = _to_numeric(df[alt])

    if "עניין_סיפוריות_ויצירתיות_20_נק" not in df.columns:
        alt = _find_col_contains("עניין_סיפוריות_ויצירתיות", "20")
        if alt and alt in df.columns:
            df["עניין_סיפוריות_ויצירתיות_20_נק"] = _to_numeric(df[alt])

    if "איכות_האיורים_25_נק" not in df.columns:
        alt25 = _find_col_contains("איכות_האיורים", "25")
        alt30 = _find_col_contains("איכות_האיורים", "30")
        if alt25 and alt25 in df.columns:
            df["איכות_האיורים_25_נק"] = _to_numeric(df[alt25])
        elif alt30 and alt30 in df.columns:
            df["איכות_האיורים_25_נק"] = _to_numeric(df[alt30])
        else:
            df["איכות_האיורים_25_נק"] = np.nan

    return df
    

#******************************************************************************


def consolidate_grades_by_mode(df: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregates numeric columns per project using mode.
    Returns a DataFrame indexed by 'מספר_פרויקט'.
    """
    numeric_cols = df.select_dtypes(include="number").columns.tolist()
    numeric_cols = [c for c in numeric_cols if c != "מספר_פרויקט"]

    return df.groupby("מספר_פרויקט")[numeric_cols].agg(
        lambda x: x.mode().iloc[0] if not x.mode().empty else None
    )


def prepare_grades_data(filepath: str) -> pd.DataFrame:
    """
    Full pipeline for both 2022/2023:
    - load (xlsx/csv)
    - clean column names
    - harmonize schema (map 2023 -> 2022 canonical)
    - drop irrelevant columns
    - aggregate numeric grades per project
    - return canonical ordered columns
    """
    ext = os.path.splitext(filepath)[1].lower()

    if ext in [".xlsx", ".xls"]:
        df = pd.read_excel(filepath)
    elif ext == ".csv":
        try:
            df = pd.read_csv(filepath, encoding="utf-8-sig")
        except UnicodeDecodeError:
            df = pd.read_csv(filepath, encoding="cp1255")
    else:
        raise ValueError(f"Unsupported file type: {ext}. Expected .xlsx/.xls/.csv")

    df = clean_column_names(df)
    df = harmonize_schema(df)
    df = df.drop(columns=["דואל", "מושב"], errors="ignore")

    df_numeric = consolidate_grades_by_mode(df)
    df_final = df_numeric.reset_index()
    df_final = df_final.dropna(subset=["מספר_פרויקט"])

    column_order = [
        "מספר_פרויקט",
        "חלק_א_טכני_15_נק",
        "איכות_התובנות",
        "איכות_האיורים",
        "עניין_סיפוריות_ויצירתיות",
        "משוב_עמיתים_5_נק",
        "נוכחות_ומשוב_לאחרים_5_נק",
        "איכות_התובנות_30_נק",
        "איכות_האיורים_25_נק",
        "עניין_סיפוריות_ויצירתיות_20_נק",
        "final_grade",
    ]

    for c in column_order:
        if c not in df_final.columns:
            df_final[c] = "" if c in ["הערות", "peer_comments", "all_comments"] else pd.NA

    return df_final[column_order]
