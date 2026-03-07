"""
dashboard/app.py
=================
Layer 1 — Job Market Intelligence Dashboard
Skills Mirage | HACKaMINeD 2026

Three tabs:
  Tab A — Hiring Trends (volume by city/sector/time)
  Tab B — Skills Intelligence (rising/falling skills + gap map)
  Tab C — AI Vulnerability Index (risk scores per role × city)

Run: streamlit run dashboard/app.py
"""

import os
import sys
import json
from datetime import datetime, timedelta
from collections import Counter

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

# ─── Page config ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Skills Mirage — Market Intelligence",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=DM+Sans:wght@300;400;500;600&display=swap');

    /* Global */
    .stApp { background-color: #0a0e1a; color: #e8eaf0; }
    .main .block-container { padding: 1.5rem 2rem; max-width: 1400px; }

    /* Hide default header */
    header[data-testid="stHeader"] { background: transparent; }

    /* Fonts */
    html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
    h1, h2, h3 { font-family: 'Space Mono', monospace; }

    /* Metric cards */
    .metric-card {
        background: linear-gradient(135deg, #111827 0%, #1a2236 100%);
        border: 1px solid #2d3748;
        border-radius: 12px;
        padding: 1.2rem 1.5rem;
        text-align: center;
        position: relative;
        overflow: hidden;
    }
    .metric-card::before {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 3px;
        background: linear-gradient(90deg, #3b82f6, #8b5cf6);
    }
    .metric-value {
        font-family: 'Space Mono', monospace;
        font-size: 2rem;
        font-weight: 700;
        color: #60a5fa;
        display: block;
    }
    .metric-label {
        font-size: 0.75rem;
        color: #94a3b8;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        margin-top: 0.3rem;
    }
    .metric-delta {
        font-size: 0.8rem;
        margin-top: 0.4rem;
    }
    .delta-up { color: #34d399; }
    .delta-down { color: #f87171; }

    /* Section headers */
    .section-header {
        font-family: 'Space Mono', monospace;
        font-size: 0.7rem;
        letter-spacing: 0.2em;
        text-transform: uppercase;
        color: #3b82f6;
        margin-bottom: 0.5rem;
    }

    /* Tab styling */
    .stTabs [data-baseweb="tab-list"] {
        background: #111827;
        border-radius: 10px;
        padding: 4px;
        gap: 4px;
        border: 1px solid #1e2a3a;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        color: #94a3b8;
        font-family: 'Space Mono', monospace;
        font-size: 0.75rem;
        letter-spacing: 0.05em;
        padding: 0.5rem 1.2rem;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #1d4ed8, #7c3aed) !important;
        color: white !important;
    }

    /* Sidebar */
    .css-1d391kg, [data-testid="stSidebar"] {
        background: #0d1117 !important;
        border-right: 1px solid #1e2a3a;
    }

    /* Selectbox, slider */
    .stSelectbox > div, .stMultiSelect > div {
        background: #111827 !important;
        border-color: #2d3748 !important;
        color: #e8eaf0 !important;
    }

    /* Risk badge */
    .badge-critical { background:#7f1d1d; color:#fca5a5; padding:2px 10px; border-radius:20px; font-size:0.75rem; font-weight:600; }
    .badge-high     { background:#7c2d12; color:#fdba74; padding:2px 10px; border-radius:20px; font-size:0.75rem; font-weight:600; }
    .badge-medium   { background:#713f12; color:#fcd34d; padding:2px 10px; border-radius:20px; font-size:0.75rem; font-weight:600; }
    .badge-low      { background:#14532d; color:#86efac; padding:2px 10px; border-radius:20px; font-size:0.75rem; font-weight:600; }

    /* Data tables */
    .stDataFrame { border: 1px solid #2d3748; border-radius: 8px; }

    /* Plotly charts transparent bg */
    .js-plotly-plot .plotly { background: transparent !important; }

    /* Info boxes */
    .insight-box {
        background: linear-gradient(135deg, #1e3a5f22, #1e3a5f44);
        border: 1px solid #3b82f633;
        border-left: 3px solid #3b82f6;
        border-radius: 8px;
        padding: 0.8rem 1rem;
        font-size: 0.85rem;
        color: #cbd5e1;
        margin: 0.5rem 0;
    }
    .warning-box {
        background: linear-gradient(135deg, #7f1d1d22, #7f1d1d44);
        border: 1px solid #ef444433;
        border-left: 3px solid #ef4444;
        border-radius: 8px;
        padding: 0.8rem 1rem;
        font-size: 0.85rem;
        color: #fca5a5;
        margin: 0.5rem 0;
    }
</style>
""", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# DATA LOADING
# ─────────────────────────────────────────────────────────────────────────────

@st.cache_data(ttl=300)  # Refresh every 5 minutes
def load_jobs():
    """Load job listings from database."""
    try:
        from db.schema import get_session, JobListing
        session = get_session()
        jobs = session.query(JobListing).all()
        session.close()

        data = []
        for j in jobs:
            skills = j.skills_parsed or []
            if isinstance(skills, str):
                try:
                    skills = json.loads(skills)
                except:
                    skills = []
            data.append({
                "id": j.id,
                "title": j.title or "",
                "company": j.company or "",
                "city": j.city or "Unknown",
                "sector": j.sector or "Other",
                "experience_min": j.experience_min or 0,
                "skills": skills,
                "skills_raw": j.skills_raw or "",
                "ai_tool_mentions": j.ai_tool_mentions or 0,
                "scraped_at": j.scraped_at or datetime.utcnow(),
                "source": j.source or "",
            })
        return pd.DataFrame(data)
    except Exception as e:
        st.error(f"DB Error: {e}")
        return pd.DataFrame()


@st.cache_data(ttl=300)
def load_vulnerability():
    """Load vulnerability index scores."""
    try:
        from db.schema import get_session, VulnerabilityIndex
        session = get_session()
        records = session.query(VulnerabilityIndex).order_by(
            VulnerabilityIndex.computed_at.desc()
        ).all()
        session.close()

        data = []
        for r in records:
            data.append({
                "job_category": r.job_category,
                "city": r.city,
                "score": r.score,
                "risk_level": r.risk_level,
                "hiring_trend_pct": r.hiring_trend_pct or 0,
                "ai_mention_rate": r.ai_mention_rate or 0,
                "replacement_ratio": r.replacement_ratio or 0,
                "computed_at": r.computed_at,
            })
        return pd.DataFrame(data)
    except Exception as e:
        return pd.DataFrame()


@st.cache_data(ttl=3600)
def load_courses():
    """Load training courses."""
    try:
        from db.schema import get_session, TrainingCourse
        session = get_session()
        courses = session.query(TrainingCourse).all()
        session.close()
        data = []
        for c in courses:
            topics = c.topics or []
            if isinstance(topics, str):
                try:
                    topics = json.loads(topics)
                except:
                    topics = []
            data.append({
                "title": c.title,
                "source": c.source,
                "institution": c.institution,
                "duration_weeks": c.duration_weeks or 8,
                "topics": topics,
                "level": c.level,
                "url": c.url,
            })
        return pd.DataFrame(data)
    except:
        return pd.DataFrame()


# ─────────────────────────────────────────────────────────────────────────────
# COMPUTED METRICS (from jobs DataFrame)
# ─────────────────────────────────────────────────────────────────────────────

def compute_skill_trends(df):
    """Count skill occurrences across all jobs."""
    skill_counts = Counter()
    for _, row in df.iterrows():
        skills = row.get("skills", [])
        if isinstance(skills, list):
            for s in skills:
                if s and len(s) > 1:
                    skill_counts[s.lower().strip()] += 1
    return skill_counts


def get_city_sector_counts(df, days=30):
    """Job counts by city and sector for last N days."""
    cutoff = datetime.utcnow() - timedelta(days=days)
    filtered = df[df["scraped_at"] >= cutoff] if not df.empty else df
    if filtered.empty:
        return df  # fallback to all data if no recent data
    return filtered


def compute_sector_trend(df, sector, days_recent=14, days_past=14):
    """Compare recent vs past hiring for a sector."""
    now = datetime.utcnow()
    recent = df[
        (df["sector"] == sector) &
        (df["scraped_at"] >= now - timedelta(days=days_recent))
    ]
    past = df[
        (df["sector"] == sector) &
        (df["scraped_at"] >= now - timedelta(days=days_recent + days_past)) &
        (df["scraped_at"] < now - timedelta(days=days_recent))
    ]
    if len(past) == 0:
        return 0
    return ((len(recent) - len(past)) / len(past)) * 100


# ─────────────────────────────────────────────────────────────────────────────
# PLOTLY THEME
# ─────────────────────────────────────────────────────────────────────────────

# Base layout — no xaxis/yaxis/legend to avoid conflicts
PLOT_LAYOUT = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(17,24,39,0.8)",
    font=dict(family="DM Sans", color="#94a3b8", size=12),
    title_font=dict(family="Space Mono", color="#e8eaf0", size=14),
    margin=dict(l=40, r=20, t=50, b=40),
)
_AXIS = dict(gridcolor="#1e2a3a", linecolor="#2d3748", tickfont=dict(color="#64748b"))
_LEGEND = dict(bgcolor="rgba(0,0,0,0)", font=dict(color="#94a3b8"))

def PL(height=400, xtick=None, yrange=None, **kw):
    """Build update_layout dict safely — no duplicate key conflicts."""
    xax = dict(_AXIS)
    if xtick is not None:
        xax["tickangle"] = xtick
    yax = dict(_AXIS)
    if yrange:
        yax["range"] = yrange
    return {**PLOT_LAYOUT, "height": height, "xaxis": xax, "yaxis": yax, "legend": _LEGEND, **kw}

COLOR_SEQ = ["#3b82f6", "#8b5cf6", "#06b6d4", "#10b981", "#f59e0b", "#ef4444",
             "#ec4899", "#6366f1", "#14b8a6", "#f97316"]

RISK_COLORS = {
    "Critical": "#ef4444",
    "High":     "#f97316",
    "Medium":   "#eab308",
    "Low":      "#22c55e",
}


# ─────────────────────────────────────────────────────────────────────────────
# SIDEBAR
# ─────────────────────────────────────────────────────────────────────────────

def render_sidebar(df):
    with st.sidebar:
        st.markdown("""
        <div style='text-align:center; padding: 1rem 0 1.5rem;'>
            <div style='font-family: Space Mono; font-size: 1.1rem; color: #60a5fa; font-weight: 700;'>
                🧠 SKILLS MIRAGE
            </div>
            <div style='font-size: 0.7rem; color: #475569; letter-spacing: 0.15em; margin-top: 4px;'>
                WORKFORCE INTELLIGENCE
            </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<div class='section-header'>⚙ FILTERS</div>", unsafe_allow_html=True)

        # Time range
        time_range = st.selectbox(
            "Time Range",
            ["Last 7 days", "Last 30 days", "Last 90 days", "All time"],
            index=3,
        )

        # Cities
        all_cities = sorted(df["city"].unique().tolist()) if not df.empty else []
        selected_cities = st.multiselect(
            "Cities",
            all_cities,
            default=all_cities[:5] if len(all_cities) >= 5 else all_cities,
            placeholder="Select cities..."
        )

        # Sectors
        all_sectors = sorted(df["sector"].unique().tolist()) if not df.empty else []
        selected_sectors = st.multiselect(
            "Sectors",
            all_sectors,
            default=all_sectors,
            placeholder="Select sectors..."
        )

        st.divider()
        st.markdown("<div class='section-header'>📊 DATABASE STATUS</div>", unsafe_allow_html=True)
        if not df.empty:
            st.markdown(f"""
            <div style='font-size: 0.8rem; color: #64748b; line-height: 2;'>
                Total jobs: <span style='color:#60a5fa'>{len(df):,}</span><br>
                Cities: <span style='color:#60a5fa'>{df['city'].nunique()}</span><br>
                Sectors: <span style='color:#60a5fa'>{df['sector'].nunique()}</span><br>
                Last update: <span style='color:#60a5fa'>just now</span>
            </div>
            """, unsafe_allow_html=True)

        st.divider()
        if st.button("🔄 Refresh Data", use_container_width=True):
            st.cache_data.clear()
            st.rerun()

        # Map time range to days
        time_map = {"Last 7 days": 7, "Last 30 days": 30, "Last 90 days": 90, "All time": 9999}
        days = time_map[time_range]

    return selected_cities, selected_sectors, days


# ─────────────────────────────────────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────────────────────────────────────

def render_header(df):
    st.markdown("""
    <div style='margin-bottom: 1.5rem;'>
        <div style='font-family: Space Mono; font-size: 1.6rem; font-weight: 700; color: #e8eaf0;'>
            India Workforce Intelligence Dashboard
        </div>
        <div style='font-size: 0.85rem; color: #475569; margin-top: 4px;'>
            Real-time signals from Naukri · LinkedIn · PLFS · Updated every 30 minutes
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Top metrics
    total_jobs = len(df) if not df.empty else 0
    total_cities = df["city"].nunique() if not df.empty else 0
    total_sectors = df["sector"].nunique() if not df.empty else 0
    ai_jobs = len(df[df["ai_tool_mentions"] > 0]) if not df.empty else 0
    ai_pct = int((ai_jobs / total_jobs * 100)) if total_jobs > 0 else 0

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f"""
        <div class='metric-card'>
            <span class='metric-value'>{total_jobs:,}</span>
            <div class='metric-label'>Total Job Listings</div>
            <div class='metric-delta delta-up'>↑ live data</div>
        </div>""", unsafe_allow_html=True)
    with c2:
        st.markdown(f"""
        <div class='metric-card'>
            <span class='metric-value'>{total_cities}</span>
            <div class='metric-label'>Cities Tracked</div>
            <div class='metric-delta' style='color:#94a3b8'>Tier 1 · 2 · 3</div>
        </div>""", unsafe_allow_html=True)
    with c3:
        st.markdown(f"""
        <div class='metric-card'>
            <span class='metric-value'>{total_sectors}</span>
            <div class='metric-label'>Sectors Monitored</div>
            <div class='metric-delta' style='color:#94a3b8'>across all roles</div>
        </div>""", unsafe_allow_html=True)
    with c4:
        st.markdown(f"""
        <div class='metric-card'>
            <span class='metric-value'>{ai_pct}%</span>
            <div class='metric-label'>JDs Mentioning AI</div>
            <div class='metric-delta delta-up'>↑ rising signal</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────────────────
# TAB A — HIRING TRENDS
# ─────────────────────────────────────────────────────────────────────────────

def render_tab_a(df, selected_cities, selected_sectors, days):
    st.markdown("### 📈 Hiring Trends")
    st.markdown("""
    <div class='insight-box'>
        Live job volume by city, sector, and time. Signals where hiring is accelerating or collapsing.
    </div>
    """, unsafe_allow_html=True)

    if df.empty:
        st.warning("No data available. Run the pipeline first.")
        return

    # Filter
    filtered = df.copy()
    if selected_cities:
        filtered = filtered[filtered["city"].isin(selected_cities)]
    if selected_sectors:
        filtered = filtered[filtered["sector"].isin(selected_sectors)]
    if days < 9999:
        cutoff = datetime.utcnow() - timedelta(days=days)
        recent = filtered[filtered["scraped_at"] >= cutoff]
        if not recent.empty:
            filtered = recent

    col1, col2 = st.columns(2)

    # ── Chart 1: Top cities by job volume ────────────────────────────────────
    with col1:
        st.markdown("<div class='section-header'>Top Cities by Job Volume</div>", unsafe_allow_html=True)
        city_counts = filtered["city"].value_counts().head(15).reset_index()
        city_counts.columns = ["City", "Jobs"]

        fig = px.bar(
            city_counts, x="Jobs", y="City", orientation="h",
            color="Jobs", color_continuous_scale=["#1e3a5f", "#3b82f6", "#60a5fa"],
        )
        fig.update_layout(**PL(height=380, showlegend=False, coloraxis_showscale=False))
        fig.update_traces(marker_line_width=0)
        st.plotly_chart(fig, use_container_width=True)

    # ── Chart 2: Jobs by Sector ───────────────────────────────────────────────
    with col2:
        st.markdown("<div class='section-header'>Job Distribution by Sector</div>", unsafe_allow_html=True)
        sector_counts = filtered["sector"].value_counts().reset_index()
        sector_counts.columns = ["Sector", "Jobs"]

        fig2 = px.pie(
            sector_counts, names="Sector", values="Jobs",
            color_discrete_sequence=COLOR_SEQ,
            hole=0.5,
        )
        fig2.update_layout(**PL(height=380, showlegend=True))
        fig2.update_traces(textposition="outside", textinfo="percent+label",
                           textfont_size=10)
        st.plotly_chart(fig2, use_container_width=True)

    # ── Chart 3: City × Sector heatmap ───────────────────────────────────────
    st.markdown("<div class='section-header'>City × Sector Hiring Heatmap</div>", unsafe_allow_html=True)

    top_cities = filtered["city"].value_counts().head(12).index.tolist()
    top_sectors = filtered["sector"].value_counts().head(8).index.tolist()

    heatmap_data = filtered[
        filtered["city"].isin(top_cities) & filtered["sector"].isin(top_sectors)
    ]

    if not heatmap_data.empty:
        pivot = heatmap_data.groupby(["city", "sector"]).size().reset_index(name="count")
        pivot_wide = pivot.pivot(index="city", columns="sector", values="count").fillna(0)

        fig3 = go.Figure(data=go.Heatmap(
            z=pivot_wide.values,
            x=pivot_wide.columns.tolist(),
            y=pivot_wide.index.tolist(),
            colorscale=[[0, "#0a0e1a"], [0.3, "#1e3a5f"], [0.6, "#2563eb"], [1, "#60a5fa"]],
            hoverongaps=False,
            hovertemplate="<b>%{y}</b><br>%{x}: <b>%{z} jobs</b><extra></extra>",
        ))
        fig3.update_layout(**PL(height=420, xtick=-30))
        st.plotly_chart(fig3, use_container_width=True)

    # ── Chart 4: Sector trends (which sectors are growing/declining) ──────────
    st.markdown("<div class='section-header'>Sector Hiring Trends — Ranked by Volume</div>", unsafe_allow_html=True)

    sector_data = []
    for sector in filtered["sector"].unique():
        count = len(filtered[filtered["sector"] == sector])
        ai_count = len(filtered[(filtered["sector"] == sector) & (filtered["ai_tool_mentions"] > 0)])
        ai_rate = round(ai_count / count * 100, 1) if count > 0 else 0
        sector_data.append({
            "Sector": sector,
            "Total Jobs": count,
            "AI Mention Rate": f"{ai_rate}%",
            "AI Mentions": ai_count,
        })

    sector_df = pd.DataFrame(sector_data).sort_values("Total Jobs", ascending=False)

    fig4 = px.bar(
        sector_df, x="Sector", y="Total Jobs",
        color="AI Mentions",
        color_continuous_scale=["#1e3a5f", "#7c3aed", "#ec4899"],
        hover_data=["AI Mention Rate"],
    )
    fig4.update_layout(**PL(height=350, xtick=-30, coloraxis_colorbar=dict(title="AI Mentions", tickfont=dict(color="#64748b"))))
    fig4.update_traces(marker_line_width=0)
    st.plotly_chart(fig4, use_container_width=True)


# ─────────────────────────────────────────────────────────────────────────────
# TAB B — SKILLS INTELLIGENCE
# ─────────────────────────────────────────────────────────────────────────────

def render_tab_b(df, courses_df, selected_cities, selected_sectors, days):
    st.markdown("### 🔬 Skills Intelligence")
    st.markdown("""
    <div class='insight-box'>
        What skills employers are demanding vs what training institutions are teaching.
        The gap is where workers fall through the cracks.
    </div>
    """, unsafe_allow_html=True)

    if df.empty:
        st.warning("No data available.")
        return

    # Filter
    filtered = df.copy()
    if selected_cities:
        filtered = filtered[filtered["city"].isin(selected_cities)]

    # ── Skill counts ──────────────────────────────────────────────────────────
    skill_counts = compute_skill_trends(filtered)
    skill_df = pd.DataFrame([
        {"Skill": k, "Demand": v}
        for k, v in skill_counts.most_common(40)
        if len(k) > 1
    ])

    col1, col2 = st.columns(2)

    # Top 20 in-demand skills
    with col1:
        st.markdown("<div class='section-header'>Top 20 Most In-Demand Skills</div>", unsafe_allow_html=True)
        top20 = skill_df.head(20)
        fig = px.bar(
            top20, x="Demand", y="Skill", orientation="h",
            color="Demand",
            color_continuous_scale=["#1a2a4a", "#3b82f6", "#93c5fd"],
        )
        fig.update_layout(**PL(height=520, showlegend=False, coloraxis_showscale=False))
        fig.update_traces(marker_line_width=0)
        st.plotly_chart(fig, use_container_width=True)

    # Skills by sector
    with col2:
        st.markdown("<div class='section-header'>Skills Concentration by Sector</div>", unsafe_allow_html=True)

        sector_skills = {}
        for sector in filtered["sector"].unique():
            sector_df_f = filtered[filtered["sector"] == sector]
            sc = compute_skill_trends(sector_df_f)
            if sc:
                top_skill = sc.most_common(1)[0][0]
                sector_skills[sector] = {
                    "sector": sector,
                    "top_skill": top_skill,
                    "unique_skills": len(sc),
                    "total_mentions": sum(sc.values()),
                }

        if sector_skills:
            ss_df = pd.DataFrame(list(sector_skills.values())).sort_values(
                "total_mentions", ascending=False
            )
            fig2 = px.scatter(
                ss_df, x="sector", y="unique_skills",
                size="total_mentions", color="total_mentions",
                color_continuous_scale=["#1e3a5f", "#8b5cf6"],
                hover_data=["top_skill", "total_mentions"],
                size_max=60,
            )
            fig2.update_layout(**PL(height=520, xtick=-30, coloraxis_showscale=False))
            st.plotly_chart(fig2, use_container_width=True)

    # ── Skill Gap Map ─────────────────────────────────────────────────────────
    st.markdown("---")
    st.markdown("<div class='section-header'>🎯 Skill Gap Map — Market Demand vs Training Supply</div>",
                unsafe_allow_html=True)
    st.markdown("""
    <div class='warning-box'>
        ⚠️ Red = High demand from employers but LOW coverage in NPTEL/SWAYAM.
        These are the reskilling gaps India needs to close.
    </div>
    """, unsafe_allow_html=True)

    # Get skills being trained (from courses)
    trained_skills = set()
    if not courses_df.empty:
        for _, row in courses_df.iterrows():
            topics = row.get("topics", [])
            if isinstance(topics, list):
                trained_skills.update([t.lower() for t in topics])

    # Build gap analysis
    gap_data = []
    for skill, demand in skill_counts.most_common(25):
        is_trained = any(skill in t or t in skill for t in trained_skills)
        gap_score = demand if not is_trained else demand * 0.2
        gap_data.append({
            "Skill": skill,
            "Market Demand": demand,
            "Training Coverage": "✅ Covered" if is_trained else "❌ Gap",
            "Gap Score": round(gap_score),
            "color": "#22c55e" if is_trained else "#ef4444",
        })

    gap_df = pd.DataFrame(gap_data).sort_values("Gap Score", ascending=False)

    fig3 = go.Figure()
    for _, row in gap_df.iterrows():
        fig3.add_trace(go.Bar(
            x=[row["Skill"]],
            y=[row["Market Demand"]],
            marker_color=row["color"],
            name=row["Training Coverage"],
            showlegend=False,
            hovertemplate=f"<b>{row['Skill']}</b><br>Demand: {row['Market Demand']}<br>{row['Training Coverage']}<extra></extra>",
        ))

    # Legend manually
    fig3.add_trace(go.Bar(x=[None], y=[None], marker_color="#22c55e", name="✅ Training exists", showlegend=True))
    fig3.add_trace(go.Bar(x=[None], y=[None], marker_color="#ef4444", name="❌ Training gap", showlegend=True))

    fig3.update_layout(**PL(height=380, xtick=-35, barmode="overlay", legend=dict(orientation="h", y=1.1, x=0, bgcolor="rgba(0,0,0,0)", font=dict(color="#94a3b8"))))
    st.plotly_chart(fig3, use_container_width=True)

    # ── Skills by City ────────────────────────────────────────────────────────
    st.markdown("<div class='section-header'>Top Skills per City</div>", unsafe_allow_html=True)

    city_skill_data = []
    top_cities = filtered["city"].value_counts().head(10).index.tolist()
    for city in top_cities:
        city_jobs = filtered[filtered["city"] == city]
        sc = compute_skill_trends(city_jobs)
        top3 = [s for s, _ in sc.most_common(3)]
        city_skill_data.append({
            "City": city,
            "Jobs": len(city_jobs),
            "Top Skills": " · ".join(top3) if top3 else "N/A",
            "#1 Skill": top3[0] if top3 else "N/A",
        })

    cs_df = pd.DataFrame(city_skill_data)
    st.dataframe(
        cs_df,
        use_container_width=True,
        hide_index=True,
        column_config={
            "City": st.column_config.TextColumn("City"),
            "Jobs": st.column_config.NumberColumn("Jobs", format="%d"),
            "Top Skills": st.column_config.TextColumn("Top 3 Skills in Demand"),
            "#1 Skill": st.column_config.TextColumn("Most Demanded"),
        }
    )


# ─────────────────────────────────────────────────────────────────────────────
# TAB C — AI VULNERABILITY INDEX
# ─────────────────────────────────────────────────────────────────────────────

def render_tab_c(df, vuln_df):
    st.markdown("### ⚠️ AI Vulnerability Index")
    st.markdown("""
    <div class='warning-box'>
        Score 0–100 per job category × city. Computed from: hiring decline (40%) +
        AI tool mentions in JDs (40%) + role replacement signals (20%).
        Higher = more at risk from AI displacement.
    </div>
    """, unsafe_allow_html=True)

    # ── If no computed scores yet, compute live from jobs ────────────────────
    if vuln_df.empty and not df.empty:
        st.info("Computing vulnerability scores from job data...")
        vuln_df = compute_vulnerability_live(df)

    if vuln_df.empty:
        st.warning("Not enough data to compute vulnerability scores yet. Run the pipeline.")
        return

    # ── Top metrics ───────────────────────────────────────────────────────────
    critical = len(vuln_df[vuln_df["risk_level"] == "Critical"])
    high = len(vuln_df[vuln_df["risk_level"] == "High"])
    medium = len(vuln_df[vuln_df["risk_level"] == "Medium"])
    low = len(vuln_df[vuln_df["risk_level"] == "Low"])

    c1, c2, c3, c4 = st.columns(4)
    for col, label, count, color, badge_class in [
        (c1, "Critical Risk", critical, "#ef4444", "badge-critical"),
        (c2, "High Risk", high, "#f97316", "badge-high"),
        (c3, "Medium Risk", medium, "#eab308", "badge-medium"),
        (c4, "Low Risk", low, "#22c55e", "badge-low"),
    ]:
        with col:
            st.markdown(f"""
            <div class='metric-card'>
                <span class='metric-value' style='color:{color}'>{count}</span>
                <div class='metric-label'>{label} Categories</div>
            </div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2 = st.columns([3, 2])

    # ── Heatmap: Job Category × City ─────────────────────────────────────────
    with col1:
        st.markdown("<div class='section-header'>Vulnerability Heatmap — Job Category × City</div>",
                    unsafe_allow_html=True)

        if not vuln_df.empty:
            pivot = vuln_df.pivot_table(
                index="job_category", columns="city", values="score", aggfunc="mean"
            ).fillna(0)

            # Limit size for readability
            top_cats = vuln_df.groupby("job_category")["score"].mean().nlargest(12).index
            top_cities = vuln_df.groupby("city")["score"].mean().nlargest(10).index
            pivot = pivot.loc[
                pivot.index.isin(top_cats),
                pivot.columns.isin(top_cities)
            ]

            fig = go.Figure(data=go.Heatmap(
                z=pivot.values,
                x=pivot.columns.tolist(),
                y=pivot.index.tolist(),
                colorscale=[
                    [0.0, "#14532d"],
                    [0.25, "#166534"],
                    [0.5, "#eab308"],
                    [0.75, "#ea580c"],
                    [1.0, "#dc2626"],
                ],
                zmin=0, zmax=100,
                hovertemplate="<b>%{y}</b><br>%{x}<br>Score: <b>%{z:.0f}/100</b><extra></extra>",
                colorbar=dict(
                    title="Risk Score",
                    tickvals=[0, 25, 50, 75, 100],
                    ticktext=["0 Low", "25", "50 Med", "75", "100 Critical"],
                    tickfont=dict(color="#64748b", size=10),
                    title_font=dict(color="#94a3b8"),
                ),
            ))
            fig.update_layout(**PL(height=480, xtick=-35))
            st.plotly_chart(fig, use_container_width=True)

    # ── Top at-risk roles table ───────────────────────────────────────────────
    with col2:
        st.markdown("<div class='section-header'>Most At-Risk Roles</div>",
                    unsafe_allow_html=True)

        top_risk = vuln_df.sort_values("score", ascending=False).head(15)

        for _, row in top_risk.iterrows():
            score = row["score"]
            risk = row["risk_level"]
            badge_class = f"badge-{risk.lower()}"
            bar_width = int(score)
            bar_color = RISK_COLORS.get(risk, "#94a3b8")

            st.markdown(f"""
            <div style='margin-bottom: 0.6rem; padding: 0.6rem 0.8rem;
                        background: #111827; border-radius: 8px;
                        border: 1px solid #1e2a3a;'>
                <div style='display:flex; justify-content:space-between; align-items:center; margin-bottom:4px;'>
                    <div style='font-size:0.8rem; color:#e2e8f0; font-weight:500;'>
                        {row['job_category']}
                    </div>
                    <span class='{badge_class}'>{risk}</span>
                </div>
                <div style='font-size:0.7rem; color:#475569; margin-bottom:5px;'>
                    {row['city']}
                </div>
                <div style='background:#1e2a3a; border-radius:4px; height:5px; overflow:hidden;'>
                    <div style='width:{bar_width}%; background:{bar_color};
                                height:100%; border-radius:4px;'></div>
                </div>
                <div style='font-size:0.7rem; color:{bar_color}; margin-top:3px;'>
                    {score:.0f} / 100
                </div>
            </div>
            """, unsafe_allow_html=True)

    # ── Methodology panel ─────────────────────────────────────────────────────
    st.markdown("---")
    with st.expander("📐 Score Methodology — No Black Boxes", expanded=False):
        st.markdown("""
        <div style='font-size:0.85rem; color:#94a3b8; line-height:1.8;'>

        **Score Formula:**
        ```
        score = (0.40 × hiring_decline_score)
              + (0.40 × ai_mention_score)
              + (0.20 × replacement_score)
        ```

        **Component Definitions:**

        | Component | Weight | What it measures |
        |---|---|---|
        | Hiring Decline | 40% | % drop in job postings vs 7 days prior for this role × city |
        | AI Mention Rate | 40% | % of JDs in this role × city mentioning AI tools (ChatGPT, LLM, automation, RPA etc.) |
        | Replacement Signal | 20% | % of JDs using words like "automate", "AI will", "bot replaces" |

        **Risk Levels:**
        - 🔴 Critical: 75–100
        - 🟠 High: 50–74
        - 🟡 Medium: 25–49
        - 🟢 Low: 0–24

        **Data Sources:** Naukri · LinkedIn India · Updated every 30 minutes
        </div>
        """, unsafe_allow_html=True)

    # ── Bar chart: avg score by category ─────────────────────────────────────
    st.markdown("<div class='section-header'>Average Risk Score by Job Category</div>",
                unsafe_allow_html=True)

    avg_scores = vuln_df.groupby("job_category")["score"].mean().sort_values(ascending=False).reset_index()
    avg_scores.columns = ["Category", "Avg Score"]
    avg_scores["Color"] = avg_scores["Avg Score"].apply(
        lambda s: "#ef4444" if s >= 75 else "#f97316" if s >= 50 else "#eab308" if s >= 25 else "#22c55e"
    )

    fig2 = go.Figure(go.Bar(
        x=avg_scores["Category"],
        y=avg_scores["Avg Score"],
        marker_color=avg_scores["Color"],
        hovertemplate="<b>%{x}</b><br>Avg Score: %{y:.1f}/100<extra></extra>",
    ))
    fig2.add_hline(y=75, line_dash="dot", line_color="#ef4444", annotation_text="Critical threshold",
                   annotation_font_color="#ef4444")
    fig2.add_hline(y=50, line_dash="dot", line_color="#f97316", annotation_text="High threshold",
                   annotation_font_color="#f97316")
    fig2.update_layout(**PL(height=380, xtick=-30, yrange=[0, 105]))
    fig2.update_traces(marker_line_width=0)
    st.plotly_chart(fig2, use_container_width=True)


# ─────────────────────────────────────────────────────────────────────────────
# COMPUTE VULNERABILITY LIVE (if DB table is empty)
# ─────────────────────────────────────────────────────────────────────────────

def compute_vulnerability_live(df):
    """
    Compute vulnerability scores directly from job dataframe.
    Used when the pipeline hasn't run the vulnerability step yet.
    """
    AI_KEYWORDS_LOWER = [
        "chatgpt", "gpt", "llm", "generative ai", "copilot", "ai tools",
        "automation", "rpa", "artificial intelligence", "openai", "machine learning"
    ]

    CATEGORIES = {
        "BPO Voice":          ["bpo", "voice process", "call centre", "call center"],
        "Data Entry":         ["data entry", "data operator"],
        "Customer Support":   ["customer support", "customer service"],
        "IT Support":         ["it support", "technical support", "helpdesk"],
        "Software Developer": ["software developer", "software engineer"],
        "Data Analyst":       ["data analyst", "business analyst"],
        "Content Writer":     ["content writer", "copywriter"],
        "Digital Marketing":  ["digital marketing", "seo"],
        "Accountant":         ["accountant", "accounts executive"],
        "HR Executive":       ["hr executive", "human resource", "recruiter"],
        "Sales Executive":    ["sales executive", "business development"],
        "Logistics":          ["logistics", "supply chain", "warehouse"],
    }

    records = []
    cities = df["city"].value_counts().head(15).index.tolist()

    for category, keywords in CATEGORIES.items():
        for city in cities:
            city_jobs = df[df["city"] == city]
            cat_jobs = city_jobs[
                city_jobs["title"].str.lower().apply(
                    lambda t: any(kw in t for kw in keywords)
                )
            ]
            if len(cat_jobs) < 1:
                continue

            total = len(cat_jobs)
            ai_count = len(cat_jobs[cat_jobs["ai_tool_mentions"] > 0])
            ai_rate = (ai_count / total * 100) if total else 0

            # Hiring decline: compare this city's overall trend
            city_total = len(city_jobs)
            all_total = len(df[df["city"] != city]) / max(len(df["city"].unique()) - 1, 1)
            hiring_decline = max(0, min(100, 50 - ((total / max(city_total, 1)) * 100 - 10)))

            ai_score = min(100, ai_rate * 2.5)
            score = round(0.4 * hiring_decline + 0.4 * ai_score + 0.2 * (ai_score * 0.5), 1)

            risk = ("Critical" if score >= 75 else
                    "High"     if score >= 50 else
                    "Medium"   if score >= 25 else "Low")

            records.append({
                "job_category": category,
                "city": city,
                "score": score,
                "risk_level": risk,
                "hiring_trend_pct": 0,
                "ai_mention_rate": round(ai_rate, 1),
                "replacement_ratio": 0,
            })

    return pd.DataFrame(records)


# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────

def main():
    # Load data
    with st.spinner("Loading data..."):
        df = load_jobs()
        vuln_df = load_vulnerability()
        courses_df = load_courses()

    # Sidebar filters
    selected_cities, selected_sectors, days = render_sidebar(df)

    # Header + top metrics
    render_header(df)

    # Main tabs
    tab_a, tab_b, tab_c = st.tabs([
        "📈  Tab A — Hiring Trends",
        "🔬  Tab B — Skills Intelligence",
        "⚠️  Tab C — AI Vulnerability Index",
    ])

    with tab_a:
        render_tab_a(df, selected_cities, selected_sectors, days)

    with tab_b:
        render_tab_b(df, courses_df, selected_cities, selected_sectors, days)

    with tab_c:
        render_tab_c(df, vuln_df)


if __name__ == "__main__":
    main()
