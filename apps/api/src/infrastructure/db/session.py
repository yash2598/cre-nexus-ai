from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from src.infrastructure.config import settings

# Pool 1: Admin / RAG Grounding Pool (Migrations, Seeding, pgvector searches)
admin_engine = create_async_engine(
    settings.database_admin_url,
    pool_size=10,
    max_overflow=10,
    pool_pre_ping=True,
)
admin_session_factory = async_sessionmaker(
    bind=admin_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

# Pool 2: Strictly Read-Only Pool (LLM-generated SQL execution ONLY)
readonly_engine = create_async_engine(
    settings.database_readonly_url,
    pool_size=10,
    max_overflow=5,
    pool_pre_ping=True,
)
readonly_session_factory = async_sessionmaker(
    bind=readonly_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)