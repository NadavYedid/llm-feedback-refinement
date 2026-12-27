"""Regression checks for historical inputs and reported estimates."""
import json
import sys
import unittest
from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
from preflight import check_public, saved_result

class TestRelease(unittest.TestCase):
    def test_baseline_feedback(self):
        import hashlib
        feedback = pd.read_excel(saved_result("baseline_generation")).rename(columns={"k":"K"})
        pairs = pd.read_csv(saved_result("baseline_pairs"))
        keys = ["I", "Target_Row_Index", "K"]
        self.assertEqual(len(feedback), 300)
        self.assertTrue(feedback.Feedback_Word_Count.between(950, 1100).all())
        for text, digest in zip(feedback.Generated_Feedback, feedback.Feedback_Hash):
            self.assertEqual(hashlib.sha256(json.dumps(text, ensure_ascii=False).encode()).hexdigest(), digest)
        for _, group in pairs.groupby("Condition_1_ID"):
            self.assertEqual(len(group.merge(feedback, on=keys, validate="1:1")), 300)

    def test_public_inputs(self):
        check_public()

    def test_notebooks(self):
        paths = list((ROOT/"notebooks").glob("*/*.ipynb"))
        self.assertEqual(len(paths),11)
        for path in paths:
            for cell in json.loads(path.read_text(encoding="utf-8"))["cells"]:
                if cell["cell_type"] == "code":
                    compile("".join(cell["source"]),str(path),"exec")

    def test_cohorts(self):
        targets = json.loads((ROOT/"manifests/cohorts.json").read_text())
        for key, size in [("zs_generation",60),("fs_generation",30),("zs_ab",60),("fs_ab",30),("cross_ab",30)]:
            cols = ["I","Target_Row_Index"]
            frame = pd.read_excel(saved_result(key),usecols=cols)
            actual = frame[cols].drop_duplicates().sort_values("I").values.tolist()
            self.assertEqual(actual,targets["ordered_targets"][:size])

    def test_holm(self):
        frame = pd.read_csv(ROOT/"results/analysis/article_inference.csv")
        self.assertEqual(len(frame),164)
        self.assertEqual(sorted(frame.groupby("Family").size()),[2,3,9,9,15,63,63])
        for _, group in frame.groupby("Family"):
            ordered = group.sort_values("P_Raw")
            expected = np.minimum(1,np.maximum.accumulate(ordered.P_Raw.to_numpy()*np.arange(len(group),0,-1)))
            np.testing.assert_allclose(ordered.P_Holm,expected,atol=1e-10)

    def test_position(self):
        summary = pd.read_csv(ROOT/"results/analysis/ab_position_inference.csv").iloc[0]
        self.assertEqual(summary.Judgments,2*summary.Unique_Pairs)
        self.assertEqual(summary.Judgments,34200)

    def test_saved_tables(self):
        tables = list((ROOT/"results/analysis").glob("*.csv"))
        self.assertEqual(len(tables),13)
        for p in tables:
            self.assertFalse(pd.read_csv(p).empty, p.name)
