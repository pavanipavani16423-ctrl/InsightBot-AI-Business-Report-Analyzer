"""
📊 InsightBot — AI Business Report Analyzer
FastAPI Backend | Powered by Groq + LLaMA 3
Endpoints: /analyze-report  /generate-insights  /summarize  /swot  /action-points
"""

from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import os, io, json, re
import pandas as pd
from groq import Groq

# ── App ───────────────────────────────────────────────────────────────────────
app = FastAPI(
    title="📊 InsightBot API",
    description="AI-powered Business Report Analyzer using Groq + LLaMA 3",
    version="1.0.0",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Helpers ───────────────────────────────────────────────────────────────────
def get_client(api_key: str) -> Groq:
    key = api_key or os.getenv("GROQ_API_KEY", "")
    if not key:
        raise HTTPException(status_code=401, detail="GROQ_API_KEY required.")
    return Groq(api_key=key)


def llm(client: Groq, prompt: str, system: str = "", temperature: float = 0.4, max_tokens: int = 1500) -> str:
    messages = []
    if system:
        messages.append({"role": "system", "content": system})
    messages.append({"role": "user", "content": prompt})
    completion = client.chat.completions.create(
        model="llama3-70b-8192",
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
    )
    return completion.choices[0].message.content


def parse_csv_preview(content: bytes, filename: str) -> str:
    """Return a text summary of a CSV file for the LLM."""
    try:
        df = pd.read_csv(io.BytesIO(content))
        rows, cols = df.shape
        col_info = ", ".join([f"{c} ({df[c].dtype})" for c in df.columns[:15]])
        numeric_stats = df.describe().to_string() if not df.select_dtypes(include="number").empty else "No numeric columns."
        sample = df.head(5).to_string(index=False)
        return (
            f"File: {filename}\n"
            f"Rows: {rows} | Columns: {cols}\n"
            f"Columns: {col_info}\n\n"
            f"Sample Data (first 5 rows):\n{sample}\n\n"
            f"Statistical Summary:\n{numeric_stats}"
        )
    except Exception as e:
        return f"CSV parse error: {e}. Raw preview:\n{content[:2000].decode(errors='replace')}"


# ── Schemas ───────────────────────────────────────────────────────────────────
class TextRequest(BaseModel):
    text: str
    api_key: str = ""
    company_name: Optional[str] = "the company"


# ── Routes ────────────────────────────────────────────────────────────────────
@app.get("/")
def root():
    return {
        "app": "📊 InsightBot — AI Business Report Analyzer",
        "version": "1.0.0",
        "endpoints": ["/analyze-report", "/generate-insights", "/summarize", "/swot", "/action-points"],
        "docs": "/docs",
    }


@app.get("/health")
def health():
    return {"status": "✅ healthy", "model": "llama3-70b-8192", "provider": "Groq"}


# ── 1. /analyze-report ────────────────────────────────────────────────────────
@app.post("/analyze-report")
async def analyze_report(
    file: Optional[UploadFile] = File(None),
    text: Optional[str] = Form(None),
    company_name: str = Form("the company"),
    api_key: str = Form(""),
):
    """
    Upload a CSV / TXT file OR paste raw text.
    Returns: executive_summary, key_metrics, trends, risks, opportunities
    """
    client = get_client(api_key)

    # Prepare report content
    if file:
        raw = await file.read()
        fname = file.filename or "report"
        if fname.endswith(".csv"):
            report_text = parse_csv_preview(raw, fname)
        else:
            report_text = raw[:6000].decode(errors="replace")
    elif text:
        report_text = text[:6000]
    else:
        raise HTTPException(status_code=400, detail="Provide a file or text.")

    system = (
        "You are a senior business analyst with 20 years of experience. "
        "Analyze reports with precision and return structured JSON only — no markdown, no prose outside JSON."
    )

    prompt = f"""Analyze this business report for {company_name} and return a JSON object with exactly these keys:
{{
  "executive_summary": "3-4 sentence overview of the business situation",
  "key_metrics": [
    {{"metric": "Revenue", "value": "...", "trend": "up/down/stable", "insight": "one line"}}
  ],
  "top_findings": ["finding 1", "finding 2", "finding 3", "finding 4", "finding 5"],
  "trends": ["trend 1", "trend 2", "trend 3"],
  "risks": ["risk 1", "risk 2", "risk 3"],
  "opportunities": ["opportunity 1", "opportunity 2", "opportunity 3"],
  "overall_health": "Excellent/Good/Fair/Poor",
  "health_score": 0-100
}}

Report Data:
{report_text}"""

    raw_response = llm(client, prompt, system, temperature=0.3, max_tokens=2000)

    match = re.search(r'\{.*\}', raw_response, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except Exception:
            pass
    return {"raw_analysis": raw_response}


# ── 2. /generate-insights ────────────────────────────────────────────────────
@app.post("/generate-insights")
async def generate_insights(req: TextRequest):
    """Deep-dive insights with competitive positioning and forecasts."""
    client = get_client(req.api_key)

    system = "You are a McKinsey-level business strategist. Provide sharp, data-driven insights in JSON only."

    prompt = f"""Generate deep business insights for {req.company_name} from this data. Return JSON:
{{
  "strategic_insights": [
    {{"title": "...", "detail": "2-3 sentences", "impact": "High/Medium/Low", "urgency": "Immediate/Short-term/Long-term"}}
  ],
  "competitive_position": "...",
  "growth_forecast": "...",
  "key_performance_gaps": ["gap 1", "gap 2", "gap 3"],
  "market_signals": ["signal 1", "signal 2", "signal 3"],
  "innovation_opportunities": ["opportunity 1", "opportunity 2"],
  "bottom_line": "One powerful sentence summarizing the business outlook."
}}

Data:
{req.text[:5000]}"""

    raw = llm(client, prompt, system, temperature=0.4, max_tokens=1800)
    match = re.search(r'\{.*\}', raw, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except Exception:
            pass
    return {"raw_insights": raw}


# ── 3. /summarize ─────────────────────────────────────────────────────────────
@app.post("/summarize")
async def summarize(req: TextRequest):
    """Multi-format summarization: executive, bullet, and one-liner."""
    client = get_client(req.api_key)

    prompt = f"""Summarize this business report for {req.company_name}. Return JSON:
{{
  "executive_summary": "Formal 3-sentence summary for C-suite",
  "bullet_summary": ["point 1", "point 2", "point 3", "point 4", "point 5"],
  "one_liner": "Single sentence TL;DR under 25 words",
  "headline": "Attention-grabbing report headline under 12 words",
  "word_count_original": {len(req.text.split())},
  "reading_time_minutes": {max(1, len(req.text.split()) // 200)}
}}

Report:
{req.text[:5000]}"""

    raw = llm(client, prompt, temperature=0.3, max_tokens=800)
    match = re.search(r'\{.*\}', raw, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except Exception:
            pass
    return {"raw_summary": raw}


# ── 4. /swot ──────────────────────────────────────────────────────────────────
@app.post("/swot")
async def swot_analysis(req: TextRequest):
    """Full SWOT + PESTEL analysis."""
    client = get_client(req.api_key)

    system = "You are a strategic business consultant. Deliver concise, actionable SWOT analysis in JSON only."

    prompt = f"""Perform a complete SWOT and brief PESTEL analysis for {req.company_name}. Return JSON:
{{
  "swot": {{
    "strengths":     [{{"point": "...", "detail": "one line"}}],
    "weaknesses":    [{{"point": "...", "detail": "one line"}}],
    "opportunities": [{{"point": "...", "detail": "one line"}}],
    "threats":       [{{"point": "...", "detail": "one line"}}]
  }},
  "pestel": {{
    "political":    "...",
    "economic":     "...",
    "social":       "...",
    "technological":"...",
    "environmental":"...",
    "legal":        "..."
  }},
  "strategic_priority": "Most critical strategic priority in one sentence."
}}

Report Data:
{req.text[:5000]}"""

    raw = llm(client, prompt, system, temperature=0.35, max_tokens=2000)
    match = re.search(r'\{.*\}', raw, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except Exception:
            pass
    return {"raw_swot": raw}


# ── 5. /action-points ─────────────────────────────────────────────────────────
@app.post("/action-points")
async def action_points(req: TextRequest):
    """Prioritized action plan with timelines, owners, and KPIs."""
    client = get_client(req.api_key)

    system = "You are a COO-level executive. Create precise, executable action plans in JSON only."

    prompt = f"""Create a prioritized action plan for {req.company_name} based on this report. Return JSON:
{{
  "immediate_actions": [
    {{
      "action": "...",
      "why": "one line rationale",
      "owner": "Role (e.g. CFO, Sales Team)",
      "deadline": "e.g. Within 2 weeks",
      "kpi": "How success is measured",
      "priority": "Critical/High/Medium"
    }}
  ],
  "short_term_actions": [ same structure, 3 items, 1-3 months ],
  "long_term_actions":  [ same structure, 2 items, 3-12 months ],
  "quick_wins": ["win 1", "win 2", "win 3"],
  "success_metrics": ["metric 1", "metric 2", "metric 3"],
  "executive_directive": "One bold directive sentence for leadership."
}}

Report:
{req.text[:5000]}"""

    raw = llm(client, prompt, system, temperature=0.4, max_tokens=2000)
    match = re.search(r'\{.*\}', raw, re.DOTALL)
    if match:
        try:
            return json.loads(match.group())
        except Exception:
            pass
    return {"raw_actions": raw}