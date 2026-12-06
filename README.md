# .IN 2030: A Data-Driven Roadmap for ccTLD Development

Prototype analytical dashboard and research dataset. Prepared as an internship research project
(Aishwarye Pandey). **Not an official NIXI publication.** Uses public data only; no confidential
NIXI or registry data.

## Run
```bash
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```
Tests (no Streamlit needed): `python -m unittest discover -s tests -v`
Static figures for the report: `python scripts/make_figures.py`

## Structure
```
app.py                  Streamlit dashboard (7 analytical pages + sources/gaps)
src/analysis.py         Pure analysis functions (tested)
src/probe.py            Optional live DS-record probe (needs internet + dnspython)
data/                   CSV datasets; every row has a source_id -> data/sources.csv
tests/                  Unit tests + UI smoke test
scripts/make_figures.py Report/slide figures
figures/                Generated PNGs
docs/research_design.md Objectives, questions, method, comparator selection, limitations
```

## Data integrity rules used
- Every numeric value traces to `sources.csv`. `basis` = reported | derived (arithmetic from reported values).
- No synthetic data. Missing indicators are listed in `data/data_gaps.csv`, not estimated.
- Population (used for per-capita density) is **approximate and must be verified** against UN WPP.
- Comparison rows have different observation dates (.kr Jun 2026, .sg Sep 2025); flagged in the dashboard.
- Roadmap targets are proposals for discussion, not NIXI plans.

## Testing status (honest note)
Unit tests (10) pass and all dashboard pages were executed against stand-in Streamlit/Plotly modules
to catch logic errors. The visual rendering in a real Streamlit session has **not** been verified in the
build environment; run it locally and report any layout or version issues.
