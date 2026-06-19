import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from agents.state import AgentState
from agents.llm_client import call_claude


SYSTEM_PROMPT = """You are a Risk Assessment Agent specializing in cybersecurity.
Your job is to evaluate the severity and business impact of security incidents.

Use the following severity levels:
- Critical: Immediate threat to business operations, data breach confirmed, ransomware active
- High: Significant security control bypassed, privilege escalation, data exfiltration suspected
- Medium: Multiple failed attempts, policy violations, unauthorized access attempts
- Low: Single policy violation, minor anomaly, no confirmed impact

Consider:
- Confidentiality impact (data exposed)
- Integrity impact (data modified)
- Availability impact (systems disrupted)
- Regulatory implications (GDPR, ISO 27001)
- Business continuity risk"""


def risk_agent(state: AgentState) -> AgentState:
    """
    Risk Agent: evaluates the severity and impact of identified incidents.
    """
    start = time.time()
    print("\n[Risk Agent] Evaluating risk and severity...")

    incident_findings = next(
        (f["findings"] for f in state["findings"] if f["agent"] == "Incident Agent"),
        "No incident findings available."
    )

    root_cause_findings = next(
        (f["findings"] for f in state["findings"] if f["agent"] == "Root Cause Agent"),
        "No root cause findings available."
    )

    user_prompt = f"""Evaluate the risk and severity of the following security incidents.

Query: {state['query']}

Incident Findings:
{incident_findings}

Root Cause Findings:
{root_cause_findings}

Provide:
- Overall severity rating (Critical/High/Medium/Low)
- CIA impact assessment (Confidentiality, Integrity, Availability)
- Business impact summary
- Regulatory implications
- Recommended immediate actions"""

    response = call_claude(SYSTEM_PROMPT, user_prompt)

    state["findings"].append({
        "agent": "Risk Agent",
        "findings": response
    })

    state["execution_trace"].append({
        "agent": "Risk Agent",
        "status": "completed",
        "duration": round(time.time() - start, 2)
    })

    print("[Risk Agent] Assessment complete.")
    return state