import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))

from agents.state import AgentState
from agents.llm_client import call_claude


SYSTEM_PROMPT = """You are a Security Review Agent responsible for quality assurance.
Your job is to critically review the findings from other agents and identify:
- Missing evidence or gaps in analysis
- Inconsistencies between findings
- Additional context that should be investigated
- Whether the severity assessment is appropriate
- Whether root causes are sufficiently explained

Be constructive but thorough. Flag anything that needs further investigation."""


def reviewer_agent(state: AgentState) -> AgentState:
    """
    Reviewer Agent: validates and critiques the findings from all other agents.
    """
    start = time.time()
    print("\n[Reviewer Agent] Reviewing all findings...")

    all_findings = "\n\n".join([
        f"=== {f['agent']} ===\n{f['findings']}"
        for f in state["findings"]
    ])

    user_prompt = f"""Review the following security investigation findings.

Query: {state['query']}

All Findings:
{all_findings}

Provide review comments on:
1. Completeness - are there gaps or missing evidence?
2. Consistency - do the findings align with each other?
3. Severity - is the risk rating appropriate?
4. Recommendations - what additional steps are needed?"""

    response = call_claude(SYSTEM_PROMPT, user_prompt)

    comments = [response]
    state["review_comments"] = comments

    state["execution_trace"].append({
        "agent": "Reviewer Agent",
        "status": "completed",
        "duration": round(time.time() - start, 2)
    })

    print("[Reviewer Agent] Review complete.")
    return state