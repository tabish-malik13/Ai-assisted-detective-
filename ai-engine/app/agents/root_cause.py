import logging
from app.agents.state import InvestigationState
from app.config import get_settings

logger = logging.getLogger("ai-engine")

HEURISTIC_PATTERNS = {
    "connection": "Database connection pool exhaustion due to high concurrent read pressure.",
    "pool": "Database connection pool exhaustion due to high concurrent read pressure.",
    "oom": "Out-of-memory condition caused by memory leak or insufficient resource limits.",
    "memory": "Out-of-memory condition caused by memory leak or insufficient resource limits.",
    "timeout": "Downstream service timeout indicating network partition or overloaded dependency.",
    "deadlock": "Database deadlock from concurrent conflicting transactions.",
}


def root_cause_agent(state: InvestigationState) -> dict:
    logger.info("[root_cause] analyzing error with historical context")

    settings = get_settings()

    if settings.openai_api_key:
        try:
            from langchain_openai import ChatOpenAI
            from langchain.schema import HumanMessage, SystemMessage

            llm = ChatOpenAI(
                temperature=0,
                openai_api_key=settings.openai_api_key,
                model="gpt-4o-mini"
            )
            messages = [
                SystemMessage(content=(
                    "You are an expert SRE AI agent performing root-cause analysis. "
                    "Given an error message and historical incident context, provide a concise, "
                    "actionable root cause in 2-3 sentences."
                )),
                HumanMessage(content=(
                    f"Service: {state['service']}\n"
                    f"Error: {state['message']}\n"
                    f"Historical Context: {state['historic_context']}"
                ))
            ]
            response = llm.invoke(messages)
            return {"root_cause": response.content}

        except Exception as e:
            logger.error(f"LLM reasoning error: {e}")
            return {"root_cause": f"LLM analysis failed. Heuristic: likely resource exhaustion."}

    msg_lower = state["message"].lower()
    for keyword, cause in HEURISTIC_PATTERNS.items():
        if keyword in msg_lower:
            return {"root_cause": cause}

    return {"root_cause": "Unknown failure pattern. Manual investigation recommended."}
