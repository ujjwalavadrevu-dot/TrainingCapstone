import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from agents.state import AgentState
from agents.llm_client import call_claude


SYSTEM_PROMPT = """You are an Incident Detection Agent specializing in cybersecurity.
Your job is to analyze security logs and identify suspicious events.

Look for:
- Failed login attempts and brute force patterns
- Unauthorized access attempts
- Privilege escalation
- New account creation with elevated permissions
- Disabled security controls (MFA, firewalls, audit logs)
- Unusual data downloads or exfiltration
- Suspicious process execution
- Ransomware indicators

Be specific and cite timestamps and usernames from the logs."""


def incident_agent(state: AgentState) -> AgentState:
    """
    Incident Agent: identifies suspicious events from retrieved evidence.
    """
    start = time.time()
    print("\n[Incident Agent] Analyzing for suspicious events...")

    chunks = state["retrieved_chunks"]
    if not chunks:
        state["findings"].append({
            "agent": "Incident Agent",
            "findings": "No evidence retrieved to analyze."
        })
        return state

    evidence = "\n\n".join([
        f"Source: {c['source']}\n{c['content']}" for c in chunks
    ])

    user_prompt = f"""Analyze the following security evidence and identify all suspicious incidents.

Query: {state['query']}

Evidence:
{evidence}

List each suspicious event with:
- Timestamp
- User/IP involved
- What happened
- Why it is suspicious"""

    response = call_claude(SYSTEM_PROMPT, user_prompt)

    state["findings"].append({
        "agent": "Incident Agent",
        "findings": response
    })

    state["execution_trace"].append({
        "agent": "Incident Agent",
        "status": "completed",
        "duration": round(time.time() - start, 2)
    })

    print("[Incident Agent] Analysis complete.")
    return state