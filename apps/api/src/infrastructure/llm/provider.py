from functools import lru_cache

from langchain_openai import ChatOpenAI, OpenAIEmbeddings

from src.infrastructure.config import settings


def _require_api_key() -> str:
    key = settings.openai_api_key.get_secret_value()
    if not key:
        raise ValueError("OPENAI_API_KEY is missing. Set it in your .env file.")
    return key


@lru_cache(maxsize=1)
def get_sql_llm() -> ChatOpenAI:
    """Reasoning OpenAI model for Text-to-SQL generation & error repair."""
    return ChatOpenAI(
        model=settings.openai_sql_model,
        api_key=_require_api_key(),
        use_responses_api=True,
        reasoning={"effort": "medium"},
        timeout=45,
        max_retries=2,
    )


@lru_cache(maxsize=1)
def get_fast_llm() -> ChatOpenAI:
    """Low-latency OpenAI model for intent routing, ChartSpec & executive summaries."""
    return ChatOpenAI(
        model=settings.openai_fast_model,
        api_key=_require_api_key(),
        use_responses_api=True,
        reasoning={"effort": "low"},
        timeout=25,
        max_retries=2,
    )


@lru_cache(maxsize=1)
def get_embeddings() -> OpenAIEmbeddings:
    """1536-dim embedding model for pgvector golden SQL & entity grounding."""
    return OpenAIEmbeddings(
        model=settings.openai_embedding_model,
        api_key=_require_api_key(),
        dimensions=settings.embedding_dim,
    )