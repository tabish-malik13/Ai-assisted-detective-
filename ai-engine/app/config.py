import os
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    kafka_broker: str = "localhost:9092"
    kafka_topic_critical: str = "production-critical-logs"
    kafka_consumer_group: str = "ai-remediation-group"

    milvus_host: str = "localhost"
    milvus_port: str = "19530"
    milvus_collection: str = "incident_embeddings"

    openai_api_key: str = ""
    slack_webhook_url: str = ""

    debug: bool = False
    log_level: str = "INFO"

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    return Settings()
