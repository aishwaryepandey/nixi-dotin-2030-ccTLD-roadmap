"""Executes every dashboard page with stand-in streamlit/plotly modules.

This validates Python/pandas logic on each page. It does NOT validate rendering;
run `streamlit run app.py` locally for that.
"""
import sys, types, importlib
from pathlib import Path
from unittest.mock import MagicMock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

st = MagicMock(name="streamlit")
st.cache_data = lambda *a, **k: (lambda f: f) if not (a and callable(a[0])) else a[0]
st.columns = lambda n, *a, **k: [MagicMock() for _ in range(n if isinstance(n, int) else len(n))]
st.slider = lambda *a, **k: a[3] if len(a) > 3 else k.get("value", 10.0)
st.number_input = lambda *a, **k: a[2] if len(a) > 2 else 6.0
st.multiselect = lambda label, options, default=None, **k: default if default is not None else list(options)
st.selectbox = lambda label, options, **k: list(options)[0]
st.checkbox = lambda label, value=False, **k: value
st.text_area = lambda label, value="", **k: value
st.button = lambda *a, **k: True          # exercise the probe branch too
st.set_page_config = lambda **k: None

sidebar = MagicMock()
state = {"page": None}
sidebar.radio = lambda label, options: state["page"] or options[0]
st.sidebar = sidebar

sys.modules["streamlit"] = st
for name in ("plotly", "plotly.express", "plotly.graph_objects"):
    sys.modules[name] = MagicMock(name=name)
sys.modules["plotly"].express = sys.modules["plotly.express"]
sys.modules["plotly"].graph_objects = sys.modules["plotly.graph_objects"]

# first import to discover page names
src = (ROOT / "app.py").read_text(encoding="utf-8")
import re
pages = re.findall(r'^    "([^"]+)": page_', src, flags=re.M)
assert len(pages) == 8, pages
for p in pages:
    state["page"] = p
    sys.modules.pop("app", None)
    importlib.import_module("app")
    print("OK page:", p)
print("ALL PAGES EXECUTED")
