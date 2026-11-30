"""Build the project reference with Sphinx and Python autodoc."""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

project = "JSON Parser: Python and Standard ML"
extensions = ["sphinx.ext.autodoc"]
exclude_patterns = ["_build", ".venv-docs"]
html_theme = "alabaster"
autodoc_member_order = "bysource"
highlight_language = "python"
