"""
📊 InsightBot — AI Business Report Analyzer
Streamlit Frontend | Streamlit + FastAPI + Groq
"""

import streamlit as st
import requests
import json
import time
import pandas as pd
import io

# ── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="InsightBot — AI Business Analyzer",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

API_BASE = "http://localhost:8000"

# ── CSS ───────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Serif+Display:ital@0;1&family=DM+Sans:wght@300;400;500;600&family=DM+Mono:wght@400;500&display=swap');

:root {
    --bg:        #f5f3ee;
    --surface:   #ffffff;
    --card:      #faf9f6;
    --border:    #e2ddd5;
    --accent:    #1a472a;
    --accent2:   #c8963e;
    --accent3:   #8b2635;
    --text:      #1c1a18;
    --muted:     #7a7268;
    --tag-bg:    #1a472a18;
    --tag-text:  #1a472a;
}

* { font-family: 'DM Sans', sans-serif; }
h1,h2,h3 { font-family: 'DM Serif Display', serif; }
code, .mono { font-family: 'DM Mono', monospace; }

.stApp { background: var(--bg); color: var(--text); }

/* Sidebar */
[data-testid="stSidebar"] {
    background: var(--accent) !important;
    border-right: none;
}
[data-testid="stSidebar"] * { color: #e8f0e9 !important; }
[data-testid="stSidebar"] .stSelectbox > div > div,
[data-testid="stSidebar"] .stTextInput > div > div > input,
[data-testid="stSidebar"] .stTextArea > div > div > textarea {
    background: #ffffff18 !important;
    border: 1px solid #ffffff30 !important;
    color: white !important;
    border-radius: 8px !important;
}

/* Hero */
.hero {
    background: var(--accent);
    border-radius: 20px;
    padding: 40px 48px;
    margin-bottom: 28px;
    position: relative;
    overflow: hidden;
    color: white;
}
.hero::after {
    content: '📊';
    position: absolute;
    right: 48px;
    top: 50%;
    transform: translateY(-50%);
    font-size: 6rem;
    opacity: 0.12;
}
.hero-tag {
    display: inline-block;
    background: #ffffff20;
    color: #a8d5b5;
    font-size: 0.72rem;
    font-weight: 600;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    padding: 4px 12px;
    border-radius: 20px;
    margin-bottom: 12px;
    font-family: 'DM Mono', monospace;
}
.hero h1 {
    font-family: 'DM Serif Display', serif;
    font-size: 2.6rem;
    margin: 0 0 8px 0;
    color: white;
    line-height: 1.15;
}
.hero p { color: #a8d5b5; margin: 0; font-size: 1rem; max-width: 500px; }

/* Cards */
.card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 16px;
    padding: 24px 28px;
    margin-bottom: 20px;
    box-shadow: 0 2px 12px rgba(26,71,42,0.06);
}
.card-title {
    font-family: 'DM Serif Display', serif;
    font-size: 1.2rem;
    color: var(--text);
    margin: 0 0 16px 0;
    display: flex;
    align-items: center;
    gap: 8px;
}

/* Metric cards */
.metric-row { display: flex; gap: 12px; margin-bottom: 20px; flex-wrap: wrap; }
.metric-card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 18px 22px;
    flex: 1;
    min-width: 140px;
    position: relative;
    overflow: hidden;
}
.metric-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 3px;
    background: var(--accent);
}
.metric-card.gold::before  { background: var(--accent2); }
.metric-card.red::before   { background: var(--accent3); }
.metric-num {
    font-family: 'DM Serif Display', serif;
    font-size: 1.8rem;
    color: var(--text);
    line-height: 1;
    margin-bottom: 4px;
}
.metric-label { font-size: 0.78rem; color: var(--muted); font-weight: 500; text-transform: uppercase; letter-spacing: 0.5px; }
.metric-note  { font-size: 0.82rem; color: var(--muted); margin-top: 4px; }

/* Tags / badges */
.tag {
    display: inline-block;
    background: var(--tag-bg);
    color: var(--tag-text);
    font-size: 0.78rem;
    font-weight: 600;
    padding: 3px 10px;
    border-radius: 20px;
    margin: 2px 3px 2px 0;
}
.tag.gold  { background: #c8963e18; color: #c8963e; }
.tag.red   { background: #8b263518; color: #8b2635; }
.tag.blue  { background: #1e3a5f18; color: #1e3a5f; }
.tag.gray  { background: #7a726818; color: #7a7268; }

/* Findings list */
.finding-item {
    display: flex;
    gap: 12px;
    padding: 12px 0;
    border-bottom: 1px solid var(--border);
    align-items: flex-start;
}
.finding-item:last-child { border-bottom: none; }
.finding-num {
    font-family: 'DM Mono', monospace;
    font-size: 0.72rem;
    color: var(--muted);
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 6px;
    padding: 2px 7px;
    flex-shrink: 0;
    margin-top: 2px;
}
.finding-text { font-size: 0.9rem; color: var(--text); line-height: 1.5; }

/* SWOT grid */
.swot-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.swot-cell {
    border-radius: 12px;
    padding: 16px 18px;
}
.swot-cell.s { background: #1a472a0d; border: 1px solid #1a472a25; }
.swot-cell.w { background: #8b26350d; border: 1px solid #8b263525; }
.swot-cell.o { background: #c8963e0d; border: 1px solid #c8963e25; }
.swot-cell.t { background: #1e3a5f0d; border: 1px solid #1e3a5f25; }
.swot-label {
    font-family: 'DM Serif Display', serif;
    font-size: 0.95rem;
    margin-bottom: 10px;
    font-weight: bold;
}
.swot-cell.s .swot-label { color: #1a472a; }
.swot-cell.w .swot-label { color: #8b2635; }
.swot-cell.o .swot-label { color: #c8963e; }
.swot-cell.t .swot-label { color: #1e3a5f; }
.swot-item {
    font-size: 0.82rem;
    color: var(--text);
    padding: 4px 0;
    border-bottom: 1px solid rgba(0,0,0,0.06);
    line-height: 1.4;
}
.swot-item:last-child { border-bottom: none; }

/* Action items */
.action-card {
    background: var(--card);
    border: 1px solid var(--border);
    border-left: 4px solid var(--accent);
    border-radius: 0 12px 12px 0;
    padding: 16px 18px;
    margin-bottom: 10px;
}
.action-card.gold { border-left-color: var(--accent2); }
.action-card.red  { border-left-color: var(--accent3); }
.action-title { font-weight: 600; font-size: 0.92rem; margin-bottom: 6px; color: var(--text); }
.action-meta  { font-size: 0.78rem; color: var(--muted); display: flex; gap: 12px; flex-wrap: wrap; }
.action-kpi   { font-size: 0.8rem; color: var(--accent); margin-top: 6px; font-style: italic; }

/* Health score */
.health-badge {
    display: inline-block;
    padding: 6px 18px;
    border-radius: 30px;
    font-family: 'DM Serif Display', serif;
    font-size: 1.1rem;
}
.health-Excellent { background: #1a472a18; color: #1a472a; }
.health-Good      { background: #c8963e18; color: #c8963e; }
.health-Fair      { background: #1e3a5f18; color: #1e3a5f; }
.health-Poor      { background: #8b263518; color: #8b2635; }

/* Progress bar */
.progress-wrap { background: var(--border); border-radius: 8px; height: 10px; overflow: hidden; margin: 8px 0; }
.progress-fill { height: 100%; background: linear-gradient(90deg, var(--accent), #2d7a45); border-radius: 8px; transition: width 0.6s; }

/* Tabs */
.stTabs [data-baseweb="tab-list"] { background: var(--surface); border-radius: 12px; border: 1px solid var(--border); padding: 4px; gap: 4px; }
.stTabs [data-baseweb="tab"] { border-radius: 8px !important; font-weight: 500; color: var(--muted) !important; }
.stTabs [aria-selected="true"] { background: var(--accent) !important; color: white !important; }

/* Inputs */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea {
    background: var(--surface) !important;
    border: 1px solid var(--border) !important;
    color: var(--text) !important;
    border-radius: 10px !important;
    font-family: 'DM Sans', sans-serif !important;
}
.stFileUploader {
    background: var(--surface) !important;
    border: 2px dashed var(--border) !important;
    border-radius: 12px !important;
}

/* Buttons */
.stButton > button {
    background: var(--accent) !important;
    color: white !important;
    border: none !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-family: 'DM Sans', sans-serif !important;
    letter-spacing: 0.2px;
    transition: all 0.2s;
}
.stButton > button:hover {
    background: #2d7a45 !important;
    transform: translateY(-1px);
    box-shadow: 0 6px 20px rgba(26,71,42,0.3) !important;
}

/* Dividers */
hr { border-color: var(--border) !important; }

/* Success/warning/error */
.stSuccess { background: #1a472a0d !important; border-color: #1a472a40 !important; }
.stWarning { background: #c8963e0d !important; border-color: #c8963e40 !important; }
</style>
""", unsafe_allow_html=True)

# ── Session State ─────────────────────────────────────────────────────────────
for key, default in {
    "analysis_result": None,
    "insights_result": None,
    "summary_result": None,
    "swot_result": None,
    "actions_result": None,
    "report_text": "",
    "company_name": "the company",
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 📊 InsightBot")
    st.markdown("<div style='color:#a8d5b5;font-size:0.82rem;margin-bottom:20px;'>AI Business Report Analyzer</div>", unsafe_allow_html=True)

    groq_api_key = st.text_input(
        "🔑 Groq API Key",
        type="password",
        placeholder="gsk_...",
        help="Free key at console.groq.com"
    )

    company_name = st.text_input(
        "🏢 Company Name",
        placeholder="e.g. Acme Corp",
        value="the company"
    )

    st.markdown("---")
    st.markdown("#### 📂 Input Method")
    input_method = st.radio(
        "Choose input",
        ["📁 Upload File", "✏️ Paste Text", "📋 Use Sample"],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown("""
    <div style='font-size:0.75rem; color:#a8d5b5; line-height:2;'>
    <b>Stack</b><br>
    • Streamlit — UI<br>
    • FastAPI — Backend<br>
    • Groq — Inference<br>
    • LLaMA 3 70B — Model<br><br>
    <b>Endpoints</b><br>
    • /analyze-report<br>
    • /generate-insights<br>
    • /summarize<br>
    • /swot<br>
    • /action-points
    </div>
    """, unsafe_allow_html=True)

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown(f"""
<div class='hero'>
  <div class='hero-tag'>AI · Business Intelligence · Groq + LLaMA 3</div>
  <h1>InsightBot</h1>
  <p>Upload any business report — get instant AI-powered insights, SWOT analysis, and a prioritized action plan.</p>
</div>
""", unsafe_allow_html=True)

# ── Input Section ─────────────────────────────────────────────────────────────
SAMPLE_REPORT = """Q3 2024 Business Performance Report — TechNova Solutions

Revenue: $4.2M (↑ 18% YoY), target was $4.0M.
Operating costs: $3.1M (↑ 22% YoY) — driven by headcount expansion (+15 engineers) and new office lease.
Net profit margin: 12% (down from 15% last year).
Customer acquisition: 340 new customers; churn rate 8% (up from 5%).

Top product: CloudSync Pro — 62% of revenue, growing 35% QoQ.
Underperformer: DataBridge Legacy — revenue declining 20% YoY; considering sunset.

Sales pipeline: $12M (3x coverage). Enterprise deals (>$100K) now 40% of pipeline.
NPS score: 52 (down from 61 in Q2). Key complaints: onboarding complexity and support response time.

Team: 142 employees. Engineering 55%, Sales 20%, Support 15%, G&A 10%.
Hiring plan: 20 more engineers by Q4 for AI feature roadmap.

Market context: 3 new competitors entered the SMB segment. Enterprise demand remains strong.
Upcoming: Series B fundraising in Q1 2025 targeting $25M.
"""

report_text = ""
if input_method == "📁 Upload File":
    uploaded = st.file_uploader(
        "Upload CSV or TXT report",
        type=["csv", "txt", "md"],
        help="Max 10MB"
    )
    if uploaded:
        raw = uploaded.read()
        if uploaded.name.endswith(".csv"):
            try:
                df = pd.read_csv(io.BytesIO(raw))
                st.dataframe(df.head(10), use_container_width=True)
                report_text = f"CSV: {uploaded.name}\n" + df.to_string()
            except Exception as e:
                report_text = raw.decode(errors="replace")
        else:
            report_text = raw.decode(errors="replace")
            st.text_area("Preview", report_text[:1000] + "...", height=150, disabled=True)

elif input_method == "✏️ Paste Text":
    report_text = st.text_area(
        "Paste your report here",
        placeholder="Paste any business report, financial summary, or data...",
        height=200,
        label_visibility="collapsed"
    )

else:  # Sample
    st.info("📋 Using built-in sample report: TechNova Q3 2024")
    st.text_area("Sample Report", SAMPLE_REPORT, height=160, disabled=True)
    report_text = SAMPLE_REPORT

st.session_state.report_text = report_text
st.session_state.company_name = company_name or "the company"

# ── Analyze Button ────────────────────────────────────────────────────────────
col_btn, col_info = st.columns([2, 3])
with col_btn:
    run_all = st.button("🔍 Analyze Report", use_container_width=True)
with col_info:
    if report_text:
        wc = len(report_text.split())
        st.markdown(f"<div style='padding:10px 0; color:#7a7268; font-size:0.85rem;'>📄 {wc:,} words ready to analyze</div>", unsafe_allow_html=True)

# ── Run Analysis ──────────────────────────────────────────────────────────────
if run_all:
    if not groq_api_key:
        st.error("⚠️ Please enter your Groq API key in the sidebar.")
    elif not report_text.strip():
        st.warning("Please provide a report first.")
    else:
        progress = st.progress(0, text="⚡ Connecting to Groq...")
        try:
            # 1. Analyze
            progress.progress(10, "📊 Analyzing report structure...")
            r = requests.post(
                f"{API_BASE}/analyze-report",
                data={"text": report_text, "company_name": company_name, "api_key": groq_api_key},
                timeout=60,
            )
            if r.status_code == 200:
                st.session_state.analysis_result = r.json()
            progress.progress(30, "💡 Generating deep insights...")

            # 2. Insights
            r2 = requests.post(
                f"{API_BASE}/generate-insights",
                json={"text": report_text, "company_name": company_name, "api_key": groq_api_key},
                timeout=60,
            )
            if r2.status_code == 200:
                st.session_state.insights_result = r2.json()
            progress.progress(50, "📝 Summarizing...")

            # 3. Summary
            r3 = requests.post(
                f"{API_BASE}/summarize",
                json={"text": report_text, "company_name": company_name, "api_key": groq_api_key},
                timeout=60,
            )
            if r3.status_code == 200:
                st.session_state.summary_result = r3.json()
            progress.progress(70, "🔀 Running SWOT analysis...")

            # 4. SWOT
            r4 = requests.post(
                f"{API_BASE}/swot",
                json={"text": report_text, "company_name": company_name, "api_key": groq_api_key},
                timeout=60,
            )
            if r4.status_code == 200:
                st.session_state.swot_result = r4.json()
            progress.progress(88, "🎯 Building action plan...")

            # 5. Action Points
            r5 = requests.post(
                f"{API_BASE}/action-points",
                json={"text": report_text, "company_name": company_name, "api_key": groq_api_key},
                timeout=60,
            )
            if r5.status_code == 200:
                st.session_state.actions_result = r5.json()

            progress.progress(100, "✅ Analysis complete!")
            time.sleep(0.5)
            progress.empty()
            st.success("✅ Full analysis complete! Scroll down to explore all insights.")

        except requests.ConnectionError:
            progress.empty()
            st.error("❌ Cannot connect to FastAPI backend. Run: `uvicorn main:app --reload --port 8000`")
        except Exception as e:
            progress.empty()
            st.error(f"Error: {e}")

# ── Results ───────────────────────────────────────────────────────────────────
if st.session_state.analysis_result:
    st.markdown("---")
    a = st.session_state.analysis_result

    # ── Top Metrics Bar ───────────────────────────────────────────────────────
    health = a.get("overall_health", "—")
    score  = a.get("health_score", 0)
    st.markdown(f"""
    <div class='metric-row'>
      <div class='metric-card'>
        <div class='metric-num'><span class='health-badge health-{health}'>{health}</span></div>
        <div class='metric-label'>Business Health</div>
      </div>
      <div class='metric-card gold'>
        <div class='metric-num'>{score}<span style='font-size:1rem;color:#7a7268;'>/100</span></div>
        <div class='metric-label'>Health Score</div>
        <div class='progress-wrap'><div class='progress-fill' style='width:{score}%;'></div></div>
      </div>
      <div class='metric-card'>
        <div class='metric-num'>{len(a.get("top_findings", []))}</div>
        <div class='metric-label'>Key Findings</div>
      </div>
      <div class='metric-card red'>
        <div class='metric-num'>{len(a.get("risks", []))}</div>
        <div class='metric-label'>Risks Identified</div>
      </div>
      <div class='metric-card'>
        <div class='metric-num'>{len(a.get("opportunities", []))}</div>
        <div class='metric-label'>Opportunities</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # ── Tabs ──────────────────────────────────────────────────────────────────
    t1, t2, t3, t4, t5 = st.tabs([
        "📊 Overview", "💡 Deep Insights", "🔀 SWOT", "🎯 Action Plan", "📝 Summary"
    ])

    # ── TAB 1: Overview ───────────────────────────────────────────────────────
    with t1:
        col1, col2 = st.columns([3, 2])
        with col1:
            st.markdown(f"""<div class='card'>
              <div class='card-title'>📋 Executive Summary</div>
              <p style='color:#3a3830;line-height:1.7;font-size:0.93rem;margin:0;'>{a.get('executive_summary','—')}</p>
            </div>""", unsafe_allow_html=True)

            st.markdown("<div class='card'><div class='card-title'>🔍 Top Findings</div>", unsafe_allow_html=True)
            for i, f in enumerate(a.get("top_findings", []), 1):
                st.markdown(f"""<div class='finding-item'>
                  <span class='finding-num'>0{i}</span>
                  <span class='finding-text'>{f}</span>
                </div>""", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

        with col2:
            st.markdown("<div class='card'><div class='card-title'>📈 Trends</div>", unsafe_allow_html=True)
            for t in a.get("trends", []):
                st.markdown(f"<div class='tag blue'>↗ {t}</div>", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

            st.markdown("<div class='card'><div class='card-title'>⚠️ Risks</div>", unsafe_allow_html=True)
            for r in a.get("risks", []):
                st.markdown(f"<div class='tag red'>⚠ {r}</div><br>", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

            st.markdown("<div class='card'><div class='card-title'>🌱 Opportunities</div>", unsafe_allow_html=True)
            for o in a.get("opportunities", []):
                st.markdown(f"<div class='tag'>✦ {o}</div><br>", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

        # Key Metrics Table
        metrics = a.get("key_metrics", [])
        if metrics:
            st.