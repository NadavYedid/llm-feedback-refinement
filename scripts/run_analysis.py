"""Execute the public notebook in order without a notebook server."""
import json
import os
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
root = Path(__file__).resolve().parents[1]
os.environ["THESIS_CODE_ROOT"] = str(root)
notebook = root / "notebooks/07_results_analysis/Article_Graphs.ipynb"
if __name__ == "__main__":
    scope = {"__name__":"__main__"}
    for i, cell in enumerate(json.loads(notebook.read_text(encoding="utf-8"))["cells"]):
        if cell["cell_type"] == "code":
            print("Cell", i, flush=True)
            exec(compile("".join(cell["source"]), f"Article_Graphs[{i}]", "exec"), scope)
