import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from agents.state import AgentState
from agents.llm_client import call_claude


SYSTEM_PROMPT = """You are a Root Cause Analysis Agent specializing in cybersecurity investigations.
Your job is to determine the underlying causes of security incidents.

Consider possible root causes such as:
- Brute-force or credential stuffing attacks
- Compromised credentials
- Insider threat or malicious insider activity
- Misconfiguration of security controls
- Malware or ransomware infection
- Social engineering or phishing
- Lack of security controls (no MFA, weak password policy)
- Insufficient monitoring and alerting

Be analytical and explain your reasoning based on the evidence."""


def root_cause_agent(state: AgentState) -> AgentState:
    """
    Root Cause Agent: determines possible causes of the incidents found.
    """
    start = time.time()
    print("\n[Root Cause Agent] Determining root causes...")

    incident_findings = next(
        (f["findings"] for f in state["findings"] if f["agent"] == "Incident Agent"),
        "No incident findings available."
    )

    chunks = state["retrieved_chunks"]
    evidence = "\n\n".join([
        f"Source: {c['source']}\n{c['content']}" for c in chunks
    ])

    user_prompt = f"""Based on the incident findings and evidence below, determine the root causes.

Query: {state['query']}

Incident Findings:
{incident_findings}

Supporting Evidence:
{evidence}

For each root cause provide:
- Root cause description
- Supporting evidence
- Likelihood (High/Medium/Low)"""

    response = call_claude(SYSTEM_PROMPT, user_prompt)

    state["findings"].append({
        "agent": "Root Cause Agent",
        "findings": response
    })

    state["execution_trace"].append({
        "agent": "Root Cause Agent",
        "status": "completed",
        "duration": round(time.time() - start, 2)
    })

    print("[Root Cause Agent] Analysis complete.")
    return state