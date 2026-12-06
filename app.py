""".IN 2030: A Data-Driven Roadmap for ccTLD Development - prototype dashboard.

Run:  streamlit run app.py

Every figure shown comes from the CSV files in /data, each row tagged with a
source_id that resolves in sources.csv. Gaps are shown as gaps, never filled.
"""
from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from src import analysis as an
from src.probe import probe_domains

SAFFRON = "#FF9933"
NAVY = "#1F3A5F"
GREY = "#8A94A6"

st.set_page_config(page_title=".IN 2030 Roadmap", page_icon="🌐", layout="wide")

st.markdown(
    """
    <style>
      .block-container {padding-top: 1.6rem;}
      div[data-testid="stMetric"] {background: rgba(31,58,95,0.06); padding: 12px 14px; border-radius: 10px;
                                   border-left: 4px solid #FF9933;}
      .note {border-left: 4px solid #8A94A6; padding: 6px 12px; background: rgba(138,148,166,0.12);
             border-radius: 6px; font-size: 0.9rem;}
    </style>
    """,
    unsafe_allow_html=True,
)


# ----------------------------------------------------------------- helpers
@st.cache_data(show_spinner=False)
def get_data() -> dict[str, pd.DataFrame]:
    return an.load_data()


def show_fig(fig) -> None:
    """Render a Plotly figure across Streamlit versions."""
    try:
        st.plotly_chart(fig, width="stretch")
    except TypeError:
        st.plotly_chart(fig, use_container_width=True)


def show_df(df: pd.DataFrame) -> None:
    """Render a DataFrame across Streamlit versions."""
    try:
        st.dataframe(df, hide_index=True, width="stretch")
    except TypeError:
        st.dataframe(df, hide_index=True, use_container_width=True)


def note(text: str) -> None:
    st.markdown(f"<div class='note'>{text}</div>", unsafe_allow_html=True)


def fmt_m(x: float) -> str:
    return f"{x / 1e6:.2f}M" if x >= 1e6 else f"{x / 1e3:,.0f}K"


def colour_map(tlds) -> dict[str, str]:
    return {t: (SAFFRON if t == ".in" else NAVY) for t in tlds}


D = get_data()
SIZE = an.add_per_capita(D["size"])
SIZE = an.comparability_flags(SIZE)
SERIES = D["series"]
SRC = D["sources"]

# ------------------------------------------------------------------- pages


def page_overview() -> None:
    st.title(".IN 2030: A Data-Driven Roadmap for ccTLD Development")
    st.caption("Prototype analytical dashboard - public data only. Prepared as an internship research project; "
               "not an official NIXI publication.")

    row_in = SIZE[SIZE["tld"] == ".in"].iloc[0]
    glob = D["global"].set_index("quarter_end")
    cc_total = glob.loc["2026-09-30", "cctld_m"] * 1e6
    top10 = SIZE[SIZE["tld"].isin([".cn", ".de", ".uk", ".ru", ".nl", ".br", ".fr", ".au", ".in", ".eu"])]
    rank = int((top10["registrations"] > row_in["registrations"]).sum()) + 1

    c1, c2, c3, c4 = st.columns(4)
    c1.metric(".IN registrations (Q3 2026)", fmt_m(row_in["registrations"]), help="DNIB/ZookNIC figure, rounded to 0.1M (S01)")
    c2.metric("Rank among top-10 ccTLDs", f"#{rank}", help="DNIB Q3 2026 top-10 ccTLD list (S01)")
    c3.metric("Share of all ccTLD registrations", f"{row_in['registrations'] / cc_total * 100:.1f}%")
    c4.metric("Registrations per 1,000 people", f"{row_in['per_1000_people']:.1f}",
              help="Crude proxy using approximate population; see Global Comparison caveats")

    g_long = an.period_growth(SERIES, ".in", "2021-06-19", "2026-09-30")
    g_recent = an.period_growth(SERIES, ".in", "2024-12-31", "2026-09-30")
    c5, c6, c7, c8 = st.columns(4)
    c5.metric("CAGR Jun 2021 - Sep 2026", f"{g_long['cagr_pct']:.1f}%")
    c6.metric("Change Dec 2024 - Sep 2026", f"{g_recent['total_change_pct']:.1f}%")
    c7.metric("Languages supported (stated)", "22", help="NIXI statement, Jun 2026 (S03)")
    c8.metric("Global ccTLD growth, YoY", f"{(151.4 / 144.8 - 1) * 100:.1f}%", help="DNIB Q3 2026 (S01)")

    st.subheader("Key messages from the data")
    st.markdown(
        f"""
        1. **Scale is large, density is low.** .IN is in the top ten ccTLDs, yet at about
           **{row_in['per_1000_people']:.1f} registrations per 1,000 people** it is the lowest of the seven registries compared.
        2. **Growth has stalled recently.** After rising from 2.7M (Jun 2021) the base is **{g_recent['total_change_pct']:.1f}%** lower
           than the 4.1M reported at end-2024 (different sources; see caveat below), while global ccTLDs grew about 4.6% year on year.
        3. **Evidence on security, abuse and Universal Acceptance is thin in public data.** The Data Gaps page lists what must be
           measured or requested before firm targets are set.
        """
    )
    note("<b>Source caveat:</b> NIXI publishes only rounded 'over' figures (3.9M in Jun 2026); DNIB shows 4.0M (Q3 2026) and "
         "4.1M (end-2024). Differences of this size are within rounding and methodology, so trend conclusions are indicative.")

    fig = px.bar(top10.sort_values("registrations", ascending=False), x="tld", y="registrations",
                 color="tld", color_discrete_map=colour_map(top10["tld"]),
                 title="Top-10 ccTLDs by registrations, 30 Sep 2026 (DNIB Q3 2026)",
                 labels={"registrations": "Registrations", "tld": "ccTLD"})
    fig.update_layout(showlegend=False)
    show_fig(fig)


def page_growth() -> None:
    st.header("Domain Growth Analysis")
    tlds = sorted(SERIES["tld"].unique())
    pick = st.multiselect("Registries", tlds, default=tlds)
    s = SERIES[SERIES["tld"].isin(pick)]
    if s.empty:
        st.info("Select at least one registry.")
        return

    fig = px.line(s, x="date", y="registrations", color="tld", markers=True, facet_col="tld", facet_col_wrap=2,
                  color_discrete_map=colour_map(s["tld"].unique()),
                  hover_data=["basis", "source_id"], title="Registrations over time (independent y-axes)")
    fig.update_yaxes(matches=None, showticklabels=True)
    fig.update_layout(showlegend=False, height=520)
    show_fig(fig)
    note("Observation windows differ by registry (set by data availability). 'derived' points are arithmetic from reported "
         "figures; see basis and source_id on hover.")

    rows = []
    for t in pick:
        sub = SERIES[SERIES["tld"] == t]
        if len(sub) >= 2:
            g = an.period_growth(SERIES, t, str(sub["date"].min().date()), str(sub["date"].max().date()))
            rows.append({"TLD": t, "From": g["start_date"], "To": g["end_date"], "Years": g["years"],
                         "Start": g["start_value"], "End": g["end_value"],
                         "Total change %": round(g["total_change_pct"], 1), "CAGR %": round(g["cagr_pct"], 2)})
    st.subheader("Growth over each registry's observation window")
    show_df(pd.DataFrame(rows))

    st.subheader("Global context")
    gl = D["global"]
    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(x=gl["quarter_end"], y=gl["all_tld_m"], name="All TLDs (M)", mode="lines+markers"))
    fig2.add_trace(go.Scatter(x=gl["quarter_end"], y=gl["cctld_m"], name="All ccTLDs (M)", mode="lines+markers",
                              connectgaps=False))
    fig2.update_layout(title="Global registrations by quarter (DNIB; some points derived)", yaxis_title="Millions")
    show_fig(fig2)

    st.subheader(".IN: figures reported by different sources")
    show_df(SERIES[SERIES["tld"] == ".in"][["date", "registrations", "basis", "source_id", "note"]])


def page_ua() -> None:
    st.header("Universal Acceptance and Multilingual Internet")
    ua = D["ua"]
    show_df(ua)

    jp_total = float(ua[ua["indicator"] == "General-use JP names total"]["value"].iloc[0])
    jp_jpn = float(ua[ua["indicator"] == "Japanese-script general-use JP names"]["value"].iloc[0])
    jp_jan = float(ua[ua["indicator"] == "Japanese-script general-use JP names (Jan 2026)"]["value"].iloc[0])
    c1, c2 = st.columns(2)
    c1.metric("Japanese-script share of general-use .jp", f"{jp_jpn / jp_total * 100:.1f}%")
    c2.metric("Change in Japanese-script names, Jan - Sep 2026", f"{(jp_jpn / jp_jan - 1) * 100:.1f}%")

    st.markdown(
        """
        **Reading this page.** NIXI states support for domain registration in 22 Indian languages (S03), which is a *supply-side*
        indicator. The benchmark from .jp shows what a *demand-side* indicator looks like: even with a long-running IDN programme,
        script-specific names are a small and recently declining share of the namespace. For .IN, no public figure for
        IDN registrations or Universal Acceptance readiness was found, so the roadmap proposes measuring both.
        """
    )
    note("UASG-style tests (email addresses and links in Indian scripts) have not yet been run. They are listed on the Data Gaps page.")


def page_security() -> None:
    st.header("DNS Security and Resilience")
    show_df(D["dnssec"])

    st.subheader(".IN authoritative name servers (IANA root zone record, S12)")
    ns = pd.DataFrame({
        "Name server": ["ns1.registry.in", "ns2.registry.in", "ns3.registry.in", "ns4.registry.in"],
        "IPv4": ["64.96.1.1", "64.96.2.1", "64.78.204.1", "64.78.205.1"],
        "IPv6": ["2620:57:4001::1", "2620:57:4002::1", "2620:171:812:1534:8::1", "2620:171:813:1534:8::1"],
    })
    show_df(ns)
    st.markdown("The delegation lists four name servers, each with IPv4 and IPv6, and a DS record in the root zone (secure delegation).")

    st.subheader("Live probe: DS records for a sample of domains")
    st.markdown("Checks whether each domain has a DS record at its parent (a signed delegation). Runs from the machine hosting "
                "this dashboard and needs internet access. A small sample is **not** a registry-wide rate.")
    default = "nixi.in\nregistry.in\ngov.in\nnic.in"
    text = st.text_area("Domains (one per line)", value=default, height=110)
    if st.button("Run probe"):
        names = [x.strip() for x in text.splitlines() if x.strip()][:50]
        res = probe_domains(names)
        show_df(res)
        ok = res["ds_present"].dropna()
        if len(ok):
            st.metric("Signed in sample", f"{int(ok.sum())} / {len(ok)}")


def page_abuse() -> None:
    st.header("DNS Abuse Mitigation and Registry Governance")
    gov = D["gov"]
    tld = st.selectbox("Registry", ["All"] + sorted(gov["tld"].unique()))
    view = gov if tld == "All" else gov[gov["tld"] == tld]
    show_df(view)

    st.subheader("Documented practice coverage")
    pivot = gov.assign(v="documented").pivot_table(index="dimension", columns="tld", values="v", aggfunc="first").fillna("")
    show_df(pivot.reset_index())
    note("A blank cell means no evidence was found <i>in the sources reviewed</i>, not that the practice does not exist. "
         "No numeric abuse statistics for ccTLDs were located; ICANN's DAAR covers gTLDs only. See Data Gaps.")


def page_compare() -> None:
    st.header("Global ccTLD Comparison")
    only_sel = st.checkbox("Selected comparison set only", value=True)
    df = SIZE[SIZE["selected"] == "Y"] if only_sel else SIZE
    df = df.copy()

    fig = px.bar(df.dropna(subset=["per_1000_people"]).sort_values("per_1000_people"), x="per_1000_people", y="tld",
                 orientation="h", color="tld", color_discrete_map=colour_map(df["tld"]),
                 title="Registrations per 1,000 people (crude density proxy)",
                 labels={"per_1000_people": "Per 1,000 people", "tld": "ccTLD"})
    fig.update_layout(showlegend=False)
    show_fig(fig)

    sc = df.dropna(subset=["per_1000_people"])
    fig2 = px.scatter(sc, x="registrations", y="per_1000_people", text="tld", size_max=40, log_x=True, log_y=True,
                      color="tld", color_discrete_map=colour_map(sc["tld"]),
                      title="Scale vs density (log-log)")
    fig2.update_traces(textposition="top center")
    fig2.update_layout(showlegend=False)
    show_fig(fig2)

    out = df[["registry", "tld", "registrations", "as_of", "per_1000_people", "date_comparable", "confidence", "source_id"]].copy()
    out["per_1000_people"] = out["per_1000_people"].round(2)
    out["as_of"] = out["as_of"].dt.date
    show_df(out)
    note("<b>Comparability:</b> rows with date_comparable = False are more than 120 days from 30 Sep 2026. Per-capita values are a "
         "crude proxy: ccTLDs also hold registrations by foreign registrants, and the .kr row combines .kr and .한국. "
         "Population figures are approximate and should be verified against UN WPP before final submission.")


def page_roadmap() -> None:
    st.header(".IN 2030 Roadmap (proposal for discussion)")
    st.markdown("Targets below are **proposals derived from the evidence on the other pages**. They are not NIXI plans or commitments.")
    show_df(D["kpis"])

    st.subheader("Growth scenario explorer")
    base_row = SERIES[(SERIES["tld"] == ".in")].sort_values("date").iloc[-1]
    g = st.slider("Assumed annual growth to end-2030 (%)", -3.0, 15.0, 10.0, 0.5)
    proj = an.scenario_projection(float(base_row["registrations"]), str(base_row["date"].date()), g / 100)
    hist = SERIES[SERIES["tld"] == ".in"].sort_values("date")

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=hist["date"], y=hist["registrations"], name="Reported", mode="lines+markers",
                             line=dict(color=SAFFRON)))
    fig.add_trace(go.Scatter(x=proj["date"], y=proj["registrations"], name=f"Scenario ({g:.1f}%/yr)", mode="lines+markers",
                             line=dict(color=NAVY, dash="dash")))
    fig.update_layout(title="Illustrative .IN scenario - not a forecast", yaxis_title="Registrations")
    show_fig(fig)

    end_val = float(proj.iloc[-1]["registrations"])
    c1, c2 = st.columns(2)
    c1.metric("Scenario value, end-2030", fmt_m(end_val))
    target = st.number_input("Target registrations (millions)", 4.0, 10.0, 6.0, 0.5)
    req = an.required_growth_for_target(float(base_row["registrations"]), str(base_row["date"].date()),
                                        target * 1e6, "2030-12-31")
    c2.metric(f"Annual growth needed for {target:.1f}M", f"{req * 100:.1f}%")
    note("MeitY has stated an aim of 'double-digit' growth (S13). At about 10%/yr from Sep 2026, .IN would reach roughly 6.0M by end-2030.")


def page_sources() -> None:
    st.header("Sources and Data Gaps")
    st.subheader("Data gaps to close before final submission")
    show_df(D["gaps"])
    st.subheader("Source register")
    show_df(SRC)


PAGES = {
    "1 Executive Overview": page_overview,
    "2 Domain Growth": page_growth,
    "3 Universal Acceptance and IDN": page_ua,
    "4 DNS Security": page_security,
    "5 DNS Abuse and Governance": page_abuse,
    "6 Global ccTLD Comparison": page_compare,
    "7 .IN 2030 Roadmap": page_roadmap,
    "Sources and Data Gaps": page_sources,
}

st.sidebar.title(".IN 2030")
choice = st.sidebar.radio("Navigate", list(PAGES.keys()))
st.sidebar.caption("Data: public sources only. Each row carries a source_id; see 'Sources and Data Gaps'.")
PAGES[choice]()
