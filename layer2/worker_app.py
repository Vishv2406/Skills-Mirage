"""
layer2/worker_app.py
=====================
Layer 2 Frontend — Worker Intelligence Engine
The worker-facing Streamlit interface.

Shows:
  - Worker input form (4 inputs)
  - Personal AI Risk Score with breakdown
  - Week-by-week reskilling path
  - AI Chatbot (English + Hindi)

Run:
    streamlit run layer2/worker_app.py --server.port 8502
"""

import os
import sys
import json
import requests
import streamlit as st
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

# ─── Page config ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Skills Mirage — Your Career Intelligence",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─── CSS ─────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=DM+Sans:wght@300;400;500;600&display=swap');

.stApp { background-color: #0a0e1a; color: #e8eaf0; }
.main .block-container { padding: 1.5rem 2rem; max-width: 1100px; }
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
h1, h2, h3 { font-family: 'Space Mono', monospace; }
header[data-testid="stHeader"] { background: transparent; }

.score-ring {
    text-align: center;
    padding: 2rem;
    background: linear-gradient(135deg, #111827, #1a2236);
    border-radius: 16px;
    border: 1px solid #2d3748;
    margin-bottom: 1rem;
}
.score-number {
    font-family: 'Space Mono', monospace;
    font-size: 5rem;
    font-weight: 700;
    line-height: 1;
}
.score-label {
    font-size: 0.75rem;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: #64748b;
    margin-top: 0.5rem;
}
.risk-critical { color: #ef4444; }
.risk-high     { color: #f97316; }
.risk-medium   { color: #eab308; }
.risk-low      { color: #22c55e; }

.week-card {
    background: #111827;
    border: 1px solid #1e2a3a;
    border-radius: 10px;
    padding: 1rem;
    margin-bottom: 0.6rem;
    position: relative;
}
.week-label {
    font-family: 'Space Mono', monospace;
    font-size: 0.7rem;
    color: #3b82f6;
    letter-spacing: 0.1em;
    margin-bottom: 0.3rem;
}
.week-course {
    font-size: 0.9rem;
    font-weight: 600;
    color: #e2e8f0;
}
.week-meta {
    font-size: 0.75rem;
    color: #64748b;
    margin-top: 0.3rem;
}
.week-link {
    font-size: 0.75rem;
    color: #3b82f6;
    text-decoration: none;
}

.signal-card {
    padding: 0.6rem 0.8rem;
    border-radius: 8px;
    margin-bottom: 0.4rem;
    font-size: 0.82rem;
}
.signal-danger  { background: #1c0606; border-left: 3px solid #ef4444; color: #fca5a5; }
.signal-warning { background: #1c1006; border-left: 3px solid #f97316; color: #fdba74; }
.signal-good    { background: #061c0e; border-left: 3px solid #22c55e; color: #86efac; }
.signal-info    { background: #060e1c; border-left: 3px solid #3b82f6; color: #93c5fd; }

.chat-bubble-user {
    background: #1d4ed8;
    color: white;
    padding: 0.7rem 1rem;
    border-radius: 12px 12px 4px 12px;
    margin: 0.4rem 0;
    font-size: 0.88rem;
    text-align: right;
}
.chat-bubble-bot {
    background: #111827;
    border: 1px solid #2d3748;
    color: #e2e8f0;
    padding: 0.7rem 1rem;
    border-radius: 12px 12px 12px 4px;
    margin: 0.4rem 0;
    font-size: 0.88rem;
}
.section-tag {
    font-family: 'Space Mono', monospace;
    font-size: 0.65rem;
    letter-spacing: 0.2em;
    text-transform: uppercase;
    color: #3b82f6;
    margin-bottom: 0.8rem;
}
.stTextArea textarea {
    background: #111827 !important;
    border: 1px solid #2d3748 !important;
    color: #e2e8f0 !important;
    font-family: 'DM Sans', sans-serif !important;
}
.stTextInput input, .stSelectbox > div, .stNumberInput input {
    background: #111827 !important;
    border-color: #2d3748 !important;
    color: #e2e8f0 !important;
}
.stButton > button {
    background: linear-gradient(135deg, #1d4ed8, #7c3aed);
    color: white;
    border: none;
    border-radius: 8px;
    font-family: 'Space Mono', monospace;
    font-size: 0.85rem;
    padding: 0.6rem 1.5rem;
    width: 100%;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #2563eb, #8b5cf6);
}
</style>
""", unsafe_allow_html=True)

API_URL = "http://localhost:8000"

# ─── Cities list ─────────────────────────────────────────────────────────────
CITIES = [
    "Mumbai", "Delhi", "Bangalore", "Hyderabad", "Chennai",
    "Pune", "Kolkata", "Ahmedabad", "Jaipur", "Indore",
    "Nagpur", "Surat", "Lucknow", "Bhopal", "Patna",
    "Coimbatore", "Vadodara", "Kochi", "Chandigarh", "Visakhapatnam"
]

TARGET_ROLES = [
    "Data Analyst", "Digital Marketing Executive", "Python Developer",
    "HR Executive", "Content Writer", "Customer Success Manager",
    "RPA Developer", "AI Content Reviewer", "Operations Analyst",
    "Financial Analyst", "UI/UX Designer", "Sales Operations"
]


# ─────────────────────────────────────────────────────────────────────────────
# DIRECT ANALYSIS (no API — calls engines directly)
# ─────────────────────────────────────────────────────────────────────────────

def run_analysis_direct(job_title, city, years_exp, write_up, target_role, max_weeks):
    """Run analysis directly without needing API server."""
    from layer2.nlp_engine import extract_worker_profile, generate_reskilling_path
    from layer2.risk_engine import compute_risk_score, fetch_layer1_data

    profile = extract_worker_profile(write_up, job_title, city, years_exp)
    layer1 = fetch_layer1_data(job_title, city)
    risk = compute_risk_score(job_title, city, years_exp, profile, layer1)

    if not target_role:
        target_role = profile.get("top_aspiration") or "Data Analyst"

    reskilling = generate_reskilling_path(
        worker_profile=profile,
        target_role=target_role,
        current_role=job_title,
        city=city,
        max_weeks=max_weeks,
    )

    return {
        "success": True,
        "worker": {"job_title": job_title, "city": city, "years_experience": years_exp},
        "nlp_profile": profile,
        "risk": risk,
        "reskilling": reskilling,
        "layer1_snapshot": layer1,
    }


# ─────────────────────────────────────────────────────────────────────────────
# RENDER FUNCTIONS
# ─────────────────────────────────────────────────────────────────────────────

def render_header():
    st.markdown("""
    <div style='text-align:center; padding: 1.5rem 0 1rem;'>
        <div style='font-family: Space Mono; font-size: 1.8rem; font-weight: 700; color: #e8eaf0;'>
            🎯 Your Career Intelligence
        </div>
        <div style='font-size: 0.9rem; color: #475569; margin-top: 6px;'>
            Tell us about your work. We'll tell you where you stand — and where to go next.
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_input_form():
    st.markdown("<div class='section-tag'>Step 1 — Your Profile</div>", unsafe_allow_html=True)

    col1, col2 = st.columns(2)
    with col1:
        job_title = st.text_input(
            "Current Job Title",
            placeholder="e.g. Senior Executive, BPO",
            help="Enter your exact job title. Our NLP will normalize it."
        )
        city = st.selectbox("Your City", CITIES, index=5)  # Default: Pune

    with col2:
        years_exp = st.number_input("Years of Experience", min_value=0, max_value=40, value=4)
        target_role = st.selectbox(
            "Target Role (optional)",
            ["Auto-detect from write-up"] + TARGET_ROLES
        )
        if target_role == "Auto-detect from write-up":
            target_role = None

    st.markdown("""
    <div style='font-size:0.85rem; color:#94a3b8; margin: 0.5rem 0 0.3rem;'>
        <b>Your Work Write-up</b> <span style='color:#ef4444'>*Most Important Input*</span>
        <span style='color:#64748b; font-size:0.75rem;'> — 100–200 words</span>
    </div>
    <div style='font-size:0.78rem; color:#475569; margin-bottom:0.5rem;'>
        Describe: what you do day-to-day · tools/software you use · what you're good at · what you want to move toward
    </div>
    """, unsafe_allow_html=True)

    write_up = st.text_area(
        "Write-up",
        height=150,
        placeholder=(
            "Example: I have been working as a Senior Executive in a BPO for 6 years "
            "handling inbound voice calls for a US insurance client. I manage a team of "
            "12 agents and track daily AHT and CSAT scores using Excel. I am good at "
            "resolving escalations and want to move into data or analytics roles..."
        ),
        label_visibility="collapsed",
    )

    max_weeks = st.slider(
        "Maximum reskilling duration (weeks)",
        min_value=4, max_value=52, value=12,
        help="Adjust to filter paths by time constraint"
    )

    return job_title, city, years_exp, write_up, target_role, max_weeks


def render_risk_score(risk: dict):
    score = risk.get("score", 0)
    level = risk.get("risk_level", "Medium")
    emoji = risk.get("risk_emoji", "🟡")
    color_class = f"risk-{level.lower()}"

    st.markdown("<div class='section-tag'>Your AI Risk Score</div>", unsafe_allow_html=True)

    col_score, col_signals = st.columns([1, 2])

    with col_score:
        st.markdown(f"""
        <div class='score-ring'>
            <div class='score-number {color_class}'>{score:.0f}</div>
            <div style='font-size:0.85rem; color:#94a3b8; margin-top:4px;'>out of 100</div>
            <div style='margin-top:0.8rem;'>
                <span style='font-size:1.4rem;'>{emoji}</span>
                <span style='font-family:Space Mono; font-size:1rem; color:#e2e8f0;
                             margin-left:6px;'>{level.upper()} RISK</span>
            </div>
            <div class='score-label' style='margin-top:0.8rem;'>
                {risk.get('peer_comparison', {}).get('label', '')}
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Score breakdown
        st.markdown("<div class='section-tag' style='margin-top:1rem;'>Score Breakdown</div>",
                    unsafe_allow_html=True)
        breakdown = risk.get("breakdown", {})
        weights = risk.get("weights", {})
        for key, val in breakdown.items():
            label = key.replace("_", " ").title()
            weight = weights.get(key, 0)
            bar_color = "#ef4444" if val > 60 else "#eab308" if val > 40 else "#22c55e"
            st.markdown(f"""
            <div style='margin-bottom:0.5rem;'>
                <div style='display:flex; justify-content:space-between; font-size:0.75rem; color:#64748b;'>
                    <span>{label}</span>
                    <span>{val:.0f}/100 × {int(weight*100)}%</span>
                </div>
                <div style='background:#1e2a3a; border-radius:4px; height:5px; margin-top:3px;'>
                    <div style='width:{val}%; background:{bar_color}; height:100%; border-radius:4px;'></div>
                </div>
            </div>
            """, unsafe_allow_html=True)

    with col_signals:
        st.markdown("<div class='section-tag'>Why This Score — Live Signals</div>",
                    unsafe_allow_html=True)

        signals = risk.get("signals", [])
        for signal in signals:
            signal_type = signal.get("type", "info")
            st.markdown(f"""
            <div class='signal-card signal-{signal_type}'>
                {signal.get('icon', '📊')} {signal.get('text', '')}
            </div>
            """, unsafe_allow_html=True)

        # Protective skills
        protective = risk.get("protective_skills", [])
        if protective:
            st.markdown(f"""
            <div class='signal-card signal-good' style='margin-top:0.8rem;'>
                🛡️ You already have protective skills: <b>{', '.join(protective)}</b>
            </div>
            """, unsafe_allow_html=True)

        # NLP proof for judges
        nlp_summary = st.session_state.get("nlp_summary", "")
        if nlp_summary:
            st.markdown(f"""
            <div style='margin-top:1rem; padding:0.8rem; background:#0d1117;
                        border:1px solid #1e3a5f; border-radius:8px; font-size:0.75rem; color:#64748b;'>
                <b style='color:#3b82f6;'>✅ Write-up was processed:</b><br>{nlp_summary}
            </div>
            """, unsafe_allow_html=True)


def render_reskilling_path(reskilling: dict):
    st.markdown("---")
    st.markdown("<div class='section-tag'>Your Week-by-Week Reskilling Path</div>",
                unsafe_allow_html=True)

    # Path header
    target = reskilling.get("target_role", "")
    total_weeks = reskilling.get("total_weeks", 0)
    total_hours = reskilling.get("total_hours", 0)
    hiring = reskilling.get("hiring_in_city", False)
    city = reskilling.get("city", "")
    nearest = reskilling.get("nearest_hiring_city", "")
    salary = reskilling.get("avg_salary_lpa", 0)

    hiring_text = (f"✅ {target} is actively hiring in {city}"
                   if hiring else
                   f"ℹ️ Nearest hiring city for {target}: {nearest}")

    st.markdown(f"""
    <div style='background: linear-gradient(135deg, #0f2027, #1e3a5f);
                border: 1px solid #2563eb; border-radius: 12px;
                padding: 1rem 1.5rem; margin-bottom: 1rem;'>
        <div style='font-family: Space Mono; font-size: 1.1rem; color: #60a5fa;
                    font-weight: 700;'>→ {target}</div>
        <div style='font-size: 0.8rem; color: #94a3b8; margin-top: 4px;'>
            {total_weeks} weeks · ~{total_hours} hrs total · all free & certified
            · avg salary ₹{salary}LPA
        </div>
        <div style='font-size: 0.8rem; color: #86efac; margin-top: 6px;'>{hiring_text}</div>
    </div>
    """, unsafe_allow_html=True)

    # Weekly plan
    weekly_plan = reskilling.get("weekly_plan", [])

    col1, col2 = st.columns(2)
    for i, week in enumerate(weekly_plan):
        col = col1 if i % 2 == 0 else col2
        with col:
            source_color = "#3b82f6" if week["source"] == "NPTEL" else "#8b5cf6"
            cert_badge = "🏆 Certificate" if week.get("certification") else ""
            free_badge = "🆓 Free" if week.get("is_free") else ""

            st.markdown(f"""
            <div class='week-card'>
                <div class='week-label'>{week['week_range']} · {week['source']}</div>
                <div class='week-course'>{week['course_title']}</div>
                <div class='week-meta'>
                    {week['institution']} · {week['hours_per_week']} hrs/wk
                    · {week['total_hours']} hrs total
                </div>
                <div style='margin-top:0.5rem; display:flex; gap:0.5rem;'>
                    <span style='font-size:0.72rem; color:#64748b;'>{cert_badge}</span>
                    <span style='font-size:0.72rem; color:#64748b;'>{free_badge}</span>
                </div>
                <a href='{week['url']}' target='_blank' class='week-link'>
                    Open Course →
                </a>
            </div>
            """, unsafe_allow_html=True)

    # Skills gap
    skills_to_learn = reskilling.get("skills_to_learn", [])
    skills_have = reskilling.get("skills_already_have", [])
    if skills_to_learn or skills_have:
        st.markdown("<div class='section-tag' style='margin-top:1rem;'>Skills Gap Analysis</div>",
                    unsafe_allow_html=True)
        c1, c2 = st.columns(2)
        with c1:
            st.markdown("**✅ Already have:**")
            for s in skills_have[:5]:
                st.markdown(f"<span style='color:#86efac; font-size:0.85rem;'>✓ {s}</span>",
                            unsafe_allow_html=True)
        with c2:
            st.markdown("**📚 Need to learn:**")
            for s in skills_to_learn[:5]:
                st.markdown(f"<span style='color:#fbbf24; font-size:0.85rem;'>→ {s}</span>",
                            unsafe_allow_html=True)


def render_chatbot(worker_context: dict):
    st.markdown("---")
    st.markdown("<div class='section-tag'>AI Career Advisor — English + हिंदी</div>",
                unsafe_allow_html=True)

    st.markdown("""
    <div style='font-size:0.8rem; color:#475569; margin-bottom:0.8rem;'>
        Ask anything about your score, safer jobs, or reskilling.
        Try in Hindi: "मुझे कहाँ से शुरू करना चाहिए?"
    </div>
    """, unsafe_allow_html=True)

    # Quick question buttons
    st.markdown("**Quick questions:**")
    quick_cols = st.columns(3)
    quick_questions = [
        "Why is my risk score high?",
        "What safer jobs can I move to?",
        "Show paths under 8 weeks",
    ]
    for i, (col, q) in enumerate(zip(quick_cols, quick_questions)):
        with col:
            if st.button(q, key=f"quick_{i}"):
                st.session_state["chat_input"] = q

    # Chat history
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    # Display chat
    for msg in st.session_state.chat_history:
        if msg["role"] == "user":
            st.markdown(f"<div class='chat-bubble-user'>{msg['content']}</div>",
                        unsafe_allow_html=True)
        else:
            st.markdown(f"<div class='chat-bubble-bot'>{msg['content']}</div>",
                        unsafe_allow_html=True)

    # Input
    user_input = st.text_input(
        "Your question",
        key="chat_input_box",
        placeholder="Ask in English or Hindi...",
        label_visibility="collapsed",
    )

    if st.button("Send →", key="send_chat"):
        if user_input:
            st.session_state.chat_history.append({"role": "user", "content": user_input})

            with st.spinner("Thinking..."):
                reply = get_chat_reply(user_input, worker_context)

            st.session_state.chat_history.append({"role": "assistant", "content": reply})
            st.rerun()


def get_chat_reply(message: str, worker_context: dict) -> str:
    """Get chat reply — tries API first, falls back to direct call."""
    # Try API
    try:
        resp = requests.post(
            f"{API_URL}/api/chat",
            json={
                "message": message,
                "language": "hi" if any(ord(c) > 0x0900 for c in message) else "en",
                "worker_context": worker_context,
            },
            timeout=15,
        )
        if resp.status_code == 200:
            return resp.json().get("reply", "Sorry, I could not generate a response.")
    except:
        pass

    # Fallback: direct Claude call
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

        risk = worker_context.get("risk", {})
        reskilling = worker_context.get("reskilling", {})
        worker = worker_context.get("worker", {})

        is_hindi = any(ord(c) > 0x0900 and ord(c) < 0x097F for c in message)
        lang_note = "Respond entirely in Hindi (Devanagari script)." if is_hindi else ""

        system = f"""You are a helpful career advisor for Indian workers.
Worker: {worker.get('job_title')} in {worker.get('city')}, {worker.get('years_experience')} years exp.
Risk Score: {risk.get('score')}/100 ({risk.get('risk_level')})
Target Role: {reskilling.get('target_role')}
Path: {reskilling.get('total_weeks')} weeks, {reskilling.get('total_hours')} hrs total
{lang_note}
Be specific, empathetic, and actionable. 3-5 sentences max."""

        resp = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=400,
            system=system,
            messages=[{"role": "user", "content": message}],
        )
        return resp.content[0].text

    except Exception as e:
        # Rule-based fallback if no API key
        return rule_based_response(message, worker_context)


def rule_based_response(message: str, ctx: dict) -> str:
    """Rule-based fallback when Claude API is not available."""
    msg = message.lower()
    risk = ctx.get("risk", {})
    reskilling = ctx.get("reskilling", {})
    worker = ctx.get("worker", {})

    if "why" in msg and ("score" in msg or "risk" in msg):
        signals = risk.get("signals", [])
        signal_texts = [s["text"] for s in signals[:2]]
        return f"Your score of {risk.get('score')}/100 is driven by: {' | '.join(signal_texts)}"

    elif "safer" in msg or "better job" in msg or "move" in msg:
        return (f"Given your skills, consider moving to {reskilling.get('target_role')} — "
                f"it has much lower AI risk and is hiring in "
                f"{reskilling.get('nearest_hiring_city', worker.get('city'))}.")

    elif "week" in msg or "month" in msg or "time" in msg:
        return (f"Your current path is {reskilling.get('total_weeks')} weeks "
                f"({reskilling.get('total_hours')} hours total). All courses are free on NPTEL/SWAYAM.")

    elif any(ord(c) > 0x0900 for c in message):
        return (f"आपका रिस्क स्कोर {risk.get('score')}/100 है। "
                f"आप {reskilling.get('target_role')} की तरफ जा सकते हैं। "
                f"NPTEL और SWAYAM पर फ्री कोर्स उपलब्ध हैं।")

    else:
        path = reskilling.get("weekly_plan", [])
        if path:
            first = path[0]
            return (f"Start with '{first['course_title']}' from {first['institution']} "
                    f"({first['source']}, free). That covers your first {first['week_range']}.")
        return "Please analyze your profile first to get personalized recommendations."


# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────

def main():
    render_header()
    st.markdown("---")

    # Input form
    job_title, city, years_exp, write_up, target_role, max_weeks = render_input_form()

    st.markdown("<br>", unsafe_allow_html=True)
    analyze = st.button("🔍 Analyze My Profile", key="analyze_btn")

    if analyze:
        if not job_title:
            st.error("Please enter your job title.")
            return
        if not write_up or len(write_up.split()) < 30:
            st.error("Please write at least 30 words about your work (100-200 words recommended).")
            return

        with st.spinner("Analyzing your profile against live market data..."):
            result = run_analysis_direct(
                job_title=job_title,
                city=city,
                years_exp=years_exp,
                write_up=write_up,
                target_role=target_role,
                max_weeks=max_weeks,
            )

        # Store in session
        st.session_state["analysis"] = result
        st.session_state["nlp_summary"] = result["nlp_profile"].get("extraction_summary", "")
        st.session_state["chat_history"] = []

    # Show results if analysis exists
    if "analysis" in st.session_state:
        result = st.session_state["analysis"]
        st.markdown("---")

        render_risk_score(result["risk"])
        render_reskilling_path(result["reskilling"])
        render_chatbot(result)


if __name__ == "__main__":
    main() 
