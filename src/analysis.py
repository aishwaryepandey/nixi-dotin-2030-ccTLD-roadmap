"""Analysis helpers for the .IN 2030 dashboard.

All functions are pure (no Streamlit/Plotly imports) so they can be unit-tested.
Every number comes from the CSV files in /data; nothing is generated here.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

_FILES = {
    "size": "registry_size.csv",
    "series": "registry_timeseries.csv",
    "global": "global_totals.csv",
    "ua": "ua_idn_indicators.csv",
    "dnssec": "dnssec_indicators.csv",
    "gov": "governance_abuse.csv",
    "gaps": "data_gaps.csv",
    "kpis": "roadmap_kpis.csv",
    "sources": "sources.csv",
}


def load_data(data_dir: Path | str = DATA_DIR) -> dict[str, pd.DataFrame]:
    """Load every dataset into a dict of DataFrames."""
    data_dir = Path(data_dir)
    out = {k: pd.read_csv(data_dir / f, encoding="utf-8") for k, f in _FILES.items()}
    out["series"]["date"] = pd.to_datetime(out["series"]["date"])
    out["global"]["quarter_end"] = pd.to_datetime(out["global"]["quarter_end"])
    return out


def add_per_capita(size: pd.DataFrame) -> pd.DataFrame:
    """Registrations per 1,000 people (crude proxy; see README caveats)."""
    df = size.copy()
    df["per_1000_people"] = df["registrations"] / (df["population_m_approx"] * 1_000_000) * 1000
    return df


def cagr(start: float, end: float, years: float) -> float:
    """Compound annual growth rate as a fraction. Raises on invalid input."""
    if start <= 0 or years <= 0:
        raise ValueError("start and years must be positive")
    return (end / start) ** (1.0 / years) - 1.0


def period_growth(series: pd.DataFrame, tld: str, start_date: str, end_date: str) -> dict:
    """Growth between the observations nearest the two dates for one TLD."""
    s = series[series["tld"] == tld].sort_values("date")
    if len(s) < 2:
        raise ValueError(f"not enough observations for {tld}")
    a = s.iloc[(s["date"] - pd.Timestamp(start_date)).abs().argmin()]
    b = s.iloc[(s["date"] - pd.Timestamp(end_date)).abs().argmin()]
    years = (b["date"] - a["date"]).days / 365.25
    if years <= 0:
        raise ValueError("start and end resolve to the same observation")
    return {
        "tld": tld,
        "start_date": a["date"].date(),
        "end_date": b["date"].date(),
        "start_value": int(a["registrations"]),
        "end_value": int(b["registrations"]),
        "years": round(years, 2),
        "total_change_pct": (b["registrations"] / a["registrations"] - 1) * 100,
        "cagr_pct": cagr(a["registrations"], b["registrations"], years) * 100,
    }


def scenario_projection(base_value: float, base_date: str, annual_growth: float, end_year: int = 2030) -> pd.DataFrame:
    """Illustrative compound-growth scenario (NOT a forecast).

    Returns year-end values from the base date's year to end_year; the first
    row is the base observation itself.
    """
    base = pd.Timestamp(base_date)
    rows = [{"date": base, "registrations": float(base_value)}]
    for y in range(base.year, end_year + 1):
        d = pd.Timestamp(f"{y}-12-31")
        yrs = (d - base).days / 365.25
        if yrs > 0:
            rows.append({"date": d, "registrations": base_value * (1 + annual_growth) ** yrs})
    return pd.DataFrame(rows)


def required_growth_for_target(base_value: float, base_date: str, target_value: float, target_date: str) -> float:
    """Annual growth rate needed to reach a target between two dates."""
    yrs = (pd.Timestamp(target_date) - pd.Timestamp(base_date)).days / 365.25
    return cagr(base_value, target_value, yrs)


def comparability_flags(size: pd.DataFrame, reference_date: str = "2026-09-30", tolerance_days: int = 120) -> pd.DataFrame:
    """Flag rows whose observation date differs from the reference by more than tolerance."""
    df = size.copy()
    df["as_of"] = pd.to_datetime(df["as_of"])
    df["days_from_reference"] = (df["as_of"] - pd.Timestamp(reference_date)).dt.days
    df["date_comparable"] = df["days_from_reference"].abs() <= tolerance_days
    return df


def source_lookup(sources: pd.DataFrame, source_id: str) -> str:
    """Human-readable citation string for a source id."""
    row = sources[sources["source_id"] == source_id]
    if row.empty:
        return source_id
    r = row.iloc[0]
    return f"[{r['source_id']}] {r['publisher']} - {r['title']} ({r['publication_date']})"
