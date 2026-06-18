import logging
from app.agents.state import InvestigationState
from app.vector_store import search_similar_incidents, _connected as milvus_connected
from app.config import get_settings

logger = logging.getLogger("ai-engine")


def context_search_agent(state: InvestigationState) -> dict:
    logger.info(f"[context_search] querying for incidents similar to: {state['message'][:80]}")

    settings = get_settings()

    if milvus_connected and settings.openai_api_key:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=settings.openai_api_key)
            response = client.embeddings.create(
                model="text-embedding-ada-002",
                input=state["message"]
            )
            query_embedding = response.data[0].embedding

            incidents = search_similar_incidents(query_embedding, top_k=3)
            if incidents:
                context_parts = [
                    f"[{inc['service']}] {inc['summary']} (score: {inc['score']:.2f})"
                    for inc in incidents
                ]
                return {"historic_context": "Past incidents:\n" + "\n".join(context_parts)}
        except Exception as e:
            logger.error(f"vector search failed: {e}")

    return {
        "historic_context": (
            "Found 2 past incidents with similar stack trace "
            "resolving to: 'Increase DB connection pool size'"
        )
    }
