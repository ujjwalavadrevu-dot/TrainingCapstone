import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st
import json
import plotly.graph_objects as go
from agents.orchestrator import run_investigation, run_investigation_parallel

# ─── Page Config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Enterprise Incident Investigation Assistant",
    page_icon="🔐",
    layout="wide"
)

# ─── Header ────────────────────────────────────────────────────────────────────
st.title("🔐 Enterprise Incident Investigation Assistant")
st.markdown("*Powered by Claude + Multi-Agent RAG Pipeline*")
st.divider()

# ─── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("⚙️ Settings")

    mode = st.radio(
        "Execution Mode",
        ["Sequential", "Parallel"],
        index=1,
        help="Parallel runs Incident, Root Cause and Risk agents simultaneously"
    )

    st.divider()
    st.header("📋 Sample Queries")
    sample_queries = [
        "Investigate failed login attempts and suspicious admin activity",
        "Analyze ransomware indicators and data exfiltration",
        "Investigate privilege escalation and unauthorized account creation",
        "Analyze suspicious insider activity and data theft"
    ]
    for q in sample_queries:
        if st.button(q, use_container_width=True):
            st.session_state["query"] = q

    st.divider()
    st.header("📁 View Logs")
    log_file = PROJECT_ROOT / "logs" / "agent_structured_logs.jsonl"
    if log_file.exists():
        with open(log_file, "r") as f:
            lines = f.readlines()
        if st.checkbox("Show structured logs"):
            for line in lines[-20:]:
                try:
                    entry = json.loads(line)
                    level = entry.get("level", "INFO")
                    color = {"INFO": "🟢", "WARN": "🟡", "ERROR": "🔴"}.get(level, "⚪")
                    st.text(f"{color} [{entry['agent']}] {entry['message']}")
                except Exception:
                    pass

# ─── Query Input ───────────────────────────────────────────────────────────────
query = st.text_area(
    "🔍 Enter your investigation query:",
    value=st.session_state.get("query", "Investigate failed login attempts and suspicious admin activity"),
    height=80
)

col1, col2 = st.columns([1, 5])
with col1:
    run_button = st.button("🚀 Investigate", type="primary", use_container_width=True)

# ─── Run Investigation ─────────────────────────────────────────────────────────
if run_button and query:
    with st.spinner("Running investigation pipeline..."):
        if mode == "Parallel":
            state = run_investigation_parallel(query)
        else:
            state = run_investigation(query)

    st.success("✅ Investigation complete!")
    st.divider()

    # ─── Execution Metrics ─────────────────────────────────────────────────────
    st.subheader("⏱️ Agent Execution Timeline")

    trace = state["execution_trace"]
    seen = {}
    for t in trace:
        seen[t["agent"]] = t
    unique_trace = list(seen.values())

    agent_names = [t["agent"] for t in unique_trace]
    durations = [t.get("duration", 0) for t in unique_trace]
    total_time = sum(durations)

    fig = go.Figure(go.Bar(
        x=durations,
        y=agent_names,
        orientation="h",
        marker_color=["#4A90D9", "#E67E22", "#E74C3C", "#9B59B6", "#2ECC71", "#1ABC9C"],
        text=[f"{d}s" for d in durations],
        textposition="outside"
    ))
    fig.update_layout(
        title=f"Agent Durations — Total: {round(total_time, 2)}s | Mode: {mode}",
        xaxis_title="Duration (seconds)",
        height=350,
        margin=dict(l=10, r=10, t=40, b=10)
    )
    st.plotly_chart(fig, use_container_width=True)

    cols = st.columns(len(unique_trace))
    for i, (col, trace_item) in enumerate(zip(cols, unique_trace)):
        with col:
            st.metric(
                label=trace_item["agent"].replace(" Agent", ""),
                value=f"{trace_item.get('duration', 0)}s"
            )

    st.divider()

    # ─── Severity Badge ────────────────────────────────────────────────────────
    risk_findings = next(
        (f["findings"] for f in state["findings"] if f["agent"] == "Risk Agent"), ""
    )
    if "critical" in risk_findings.lower():
        st.error("🔴 Overall Severity: CRITICAL")
    elif "high" in risk_findings.lower():
        st.warning("🟠 Overall Severity: HIGH")
    elif "medium" in risk_findings.lower():
        st.info("🟡 Overall Severity: MEDIUM")
    else:
        st.success("🟢 Overall Severity: LOW")

    st.divider()

    # ─── Final Report ──────────────────────────────────────────────────────────
    st.subheader("📄 Incident Investigation Report")
    st.markdown(state["final_report"])

    st.divider()

    # ─── Agent Findings Expanders ──────────────────────────────────────────────
    st.subheader("🔎 Detailed Agent Findings")
    for finding in state["findings"]:
        with st.expander(f"📌 {finding['agent']}"):
            st.markdown(finding["findings"])

    if state["review_comments"]:
        with st.expander("📝 Reviewer Comments"):
            for comment in state["review_comments"]:
                st.markdown(comment)

    st.divider()
    st.subheader("🔁 Execution Trace")
    for t in unique_trace:
        status_icon = "✅" if t["status"] == "completed" else "❌"
        st.text(f"{status_icon}  {t['agent']:<25} {t['status']:<12} {t.get('duration', 'N/A')}s")