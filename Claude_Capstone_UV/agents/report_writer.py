import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from agents.state import AgentState
from agents.llm_client import call_claude


SYSTEM_PROMPT = """You are a Security Report Writer specializing in incident investigation reports.
Your job is to produce a clear, professional, and structured incident investigation report.

The report must include:
1. Executive Summary
2. Evidence Retrieved
3. Incident Findings
4. Root Cause Analysis
5. Risk Assessment
6. Review Comments
7. Recommendations

Use clear headings and professional language suitable for both technical and non-technical audiences."""


def report_writer_agent(state: AgentState) -> AgentState:
    """
    Report Writer Agent: generates the final incident investigation report.
    """
    start = time.time()
    print("\n[Report Writer Agent] Generating final report...")

    findings_text = "\n\n".join([
        f"=== {f['agent']} ===\n{f['findings']}"
        for f in state["findings"]
    ])

    review_text = "\n".join(state["review_comments"]) if state["review_comments"] else "No review comments."

    sources = list({c["source"] for c in state["retrieved_chunks"]})

    user_prompt = f"""Generate a comprehensive incident investigation report based on the following.

User Query: {state['query']}

Evidence Sources:
{chr(10).join(f'- {s}' for s in sources)}

Agent Findings:
{findings_text}

Review Comments:
{review_text}

Write a professional incident investigation report with all required sections."""

    response = call_claude(SYSTEM_PROMPT, user_prompt, max_tokens=2048)

    state["final_report"] = response

    state["execution_trace"].append({
        "agent": "Report Writer Agent",
        "status": "completed",
        "duration": round(time.time() - start, 2)
    })

    print("[Report Writer Agent] Report generated.")
    return state