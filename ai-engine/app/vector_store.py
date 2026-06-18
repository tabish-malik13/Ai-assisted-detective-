import logging
from pymilvus import connections, Collection, FieldSchema, CollectionSchema, DataType, utility
from app.config import get_settings

logger = logging.getLogger("ai-engine")

_connected = False


def connect():
    global _connected
    if _connected:
        return True

    settings = get_settings()
    try:
        connections.connect("default", host=settings.milvus_host, port=settings.milvus_port)
        _connected = True
        logger.info(f"milvus connected at {settings.milvus_host}:{settings.milvus_port}")
        _ensure_collection()
        return True
    except Exception as e:
        logger.warning(f"milvus unavailable ({e}), context search will use fallback")
        return False


def _ensure_collection():
    settings = get_settings()
    if utility.has_collection(settings.milvus_collection):
        return

    fields = [
        FieldSchema(name="id", dtype=DataType.INT64, is_primary=True, auto_id=True),
        FieldSchema(name="trace_id", dtype=DataType.VARCHAR, max_length=128),
        FieldSchema(name="service", dtype=DataType.VARCHAR, max_length=128),
        FieldSchema(name="summary", dtype=DataType.VARCHAR, max_length=2048),
        FieldSchema(name="embedding", dtype=DataType.FLOAT_VECTOR, dim=1536),
    ]
    schema = CollectionSchema(fields, description="Historical incident embeddings")
    Collection(name=settings.milvus_collection, schema=schema)
    logger.info(f"created milvus collection: {settings.milvus_collection}")


def search_similar_incidents(query_embedding: list[float], top_k: int = 3) -> list[dict]:
    if not _connected:
        return []

    try:
        settings = get_settings()
        collection = Collection(settings.milvus_collection)
        collection.load()

        results = collection.search(
            data=[query_embedding],
            anns_field="embedding",
            param={"metric_type": "COSINE", "params": {"nprobe": 10}},
            limit=top_k,
            output_fields=["trace_id", "service", "summary"]
        )

        incidents = []
        for hits in results:
            for hit in hits:
                incidents.append({
                    "trace_id": hit.entity.get("trace_id"),
                    "service": hit.entity.get("service"),
                    "summary": hit.entity.get("summary"),
                    "score": hit.score
                })
        return incidents

    except Exception as e:
        logger.error(f"milvus search failed: {e}")
        return []


def store_incident(trace_id: str, service: str, summary: str, embedding: list[float]):
    if not _connected:
        return

    try:
        settings = get_settings()
        collection = Collection(settings.milvus_collection)
        collection.insert([[trace_id], [service], [summary], [embedding]])
        collection.flush()
    except Exception as e:
        logger.error(f"failed to store incident: {e}")
