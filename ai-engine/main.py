import threading
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import JSONResponse
import uvicorn

from app.config import get_settings
from app.consumer import start_consumer
from app import vector_store

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)
logger = logging.getLogger("ai-engine")


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    logger.info("=" * 60)
    logger.info("AI Remediation Engine starting")
    logger.info(f"  kafka_broker  = {settings.kafka_broker}")
    logger.info(f"  milvus        = {settings.milvus_host}:{settings.milvus_port}")
    logger.info(f"  openai_key    = {'configured' if settings.openai_api_key else 'not set'}")
    logger.info(f"  slack_webhook = {'configured' if settings.slack_webhook_url else 'not set'}")
    logger.info("=" * 60)

    vector_store.connect()

    consumer_thread = threading.Thread(target=start_consumer, daemon=True, name="kafka-consumer")
    consumer_thread.start()

    yield

    logger.info("AI Remediation Engine shutting down")


app = FastAPI(
    title="AI Remediation Engine",
    description="Stateful multi-agent system for autonomous log analysis and incident remediation.",
    version="1.0.0",
    lifespan=lifespan
)


@app.get("/health")
async def health():
    settings = get_settings()
    return {
        "status": "ok",
        "engine": "v1.0.0",
        "kafka_broker": settings.kafka_broker,
        "milvus_connected": vector_store._connected,
        "openai_configured": bool(settings.openai_api_key),
    }


@app.post("/investigate")
async def investigate(payload: dict):
    from app.workflow import run_investigation
    try:
        result = run_investigation(payload)
        return JSONResponse(content=result, status_code=200)
    except Exception as e:
        logger.error(f"investigation failed: {e}", exc_info=True)
        return JSONResponse(content={"error": str(e)}, status_code=500)


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
