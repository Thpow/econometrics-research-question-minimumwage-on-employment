"""
merge_suite.py
--------------
Concatenates the three source notebooks into suite.ipynb.
suite.ipynb is gitignored — regenerate it locally by running:

    python merge_suite.py

Each source notebook becomes a collapsible section in JupyterLab
(collapse the heading cell to hide its content).

Source order:
  1. minwage_employment_data_aggregate.ipynb   — Data collection & saving
  2. minwage_employment_data_analysis.ipynb    — Pre-modeling analysis
  3. minwage_employment_econometrics.ipynb     — Econometric models
"""

import warnings
warnings.filterwarnings("ignore", message=".*missing an id field.*")
import nbformat
from pathlib import Path

OUTPUT = Path("suite.ipynb")

SOURCES = [
    (
        "minwage_employment_data_aggregate.ipynb",
        "Part 1 — Data Collection & Aggregation",
        "Scrapes all data sources, saves raw CSVs to `data/raw/`, "
        "and writes the merged dataset to `data/processed/minwage_employment_merged.csv`.",
    ),
    (
        "minwage_employment_data_analysis.ipynb",
        "Part 2 — Pre-Modeling Data Analysis",
        "Audits the merged dataset: dimensions, missingness, distributions, "
        "treatment balance, correlation, VIF, outliers, and modeling checklist.",
    ),
    (
        "minwage_employment_econometrics.ipynb",
        "Part 3 — Econometric Analysis",
        "OLS models (bivariate → full controls → continuous treatment), "
        "results comparison table, coefficient plot, and residual diagnostics.",
    ),
]


def make_divider_cell(title: str, description: str, source_file: str) -> nbformat.NotebookNode:
    source = (
        f"# {title}\n\n"
        f"{description}\n\n"
        f"> **Source notebook:** `{source_file}`  \n"
        f"> *Edit `{source_file}` then re-run `python merge_suite.py` to sync.*\n\n"
        f"---"
    )
    return nbformat.v4.new_markdown_cell(source)


def merge():
    suite = nbformat.v4.new_notebook()
    suite.metadata["kernelspec"] = {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3",
    }

    # Top-level title cell
    suite.cells.append(
        nbformat.v4.new_markdown_cell(
            "# Minimum Wage & Employment — Full Suite\n\n"
            "**Research Question:** What is the causal effect of increases in the minimum wage "
            "on employment outcomes compared to states using the federal minimum wage?\n\n"
            "This notebook is **auto-generated** from three source notebooks. "
            "Do not edit it directly — edit the source notebooks and re-run:\n\n"
            "```bash\n"
            "python merge_suite.py\n"
            "```\n\n"
            "| Part | Notebook | Purpose |\n"
            "|------|----------|---------|\n"
            "| 1 | `minwage_employment_data_aggregate.ipynb` | Scrape & save data |\n"
            "| 2 | `minwage_employment_data_analysis.ipynb` | Pre-modeling audit |\n"
            "| 3 | `minwage_employment_econometrics.ipynb` | OLS models & diagnostics |"
        )
    )

    for source_file, title, description in SOURCES:
        path = Path(source_file)
        if not path.exists():
            print(f"  WARNING: {source_file} not found — skipping.")
            continue

        nb = nbformat.read(path, as_version=4)
        import uuid
        for cell in nb.cells:
            if 'id' not in cell or not cell.get('id'):
                cell['id'] = uuid.uuid4().hex[:8]
        print(f"  {source_file}: {len(nb.cells)} cells")

        suite.cells.append(make_divider_cell(title, description, source_file))
        suite.cells.extend(nb.cells)

    nbformat.write(suite, OUTPUT)
    total = len(suite.cells)
    print(f"\nWritten: {OUTPUT}  ({total} cells total)")
    print("Tip: In JupyterLab, click the blue bar next to any '# Part N' heading to collapse that section.")


if __name__ == "__main__":
    print("Merging notebooks into suite.ipynb ...\n")
    merge()
