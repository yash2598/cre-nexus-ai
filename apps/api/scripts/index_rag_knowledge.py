import asyncio
from sqlalchemy import delete, select

from src.infrastructure.db.models import (
    EntityValueIndex,
    GoldenSQLExample,
    Lease,
    MarketTransaction,
    Property,
)
from src.infrastructure.db.session import admin_session_factory
from src.infrastructure.llm.provider import get_embeddings

GOLDEN_EXAMPLES = [
    {
        "question": "What is the average cap rate by asset type?",
        "sql_query": (
            "SELECT p.asset_type, ROUND(AVG(mt.cap_rate), 2) AS avg_cap_rate "
            "FROM properties p "
            "JOIN market_transactions mt ON p.id = mt.property_id "
            "GROUP BY p.asset_type ORDER BY avg_cap_rate ASC;"
        ),
        "notes": "Joins properties to market_transactions for cap rate aggregation.",
    },
    {
        "question": "Show active annual rent and leased square footage by tenant industry",
        "sql_query": (
            "SELECT l.tenant_industry, SUM(l.annual_rent_usd) AS total_annual_rent, "
            "SUM(l.leased_sqft) AS total_leased_sqft "
            "FROM leases l WHERE l.lease_status = 'ACTIVE' "
            "GROUP BY l.tenant_industry ORDER BY total_annual_rent DESC;"
        ),
        "notes": "Filters strictly on LeaseStatus.ACTIVE enum.",
    },
    {
        "question": "Compare total transaction volume brokered by each brokerage firm",
        "sql_query": (
            "SELECT brokerage_firm, COUNT(*) AS deal_count, "
            "SUM(sale_price_usd) AS total_volume_usd "
            "FROM market_transactions "
            "GROUP BY brokerage_firm ORDER BY total_volume_usd DESC;"
        ),
        "notes": "Aggregates institutional sales volume by brokerage_firm.",
    },
]


async def index_knowledge() -> None:
    embedder = get_embeddings()

    async with admin_session_factory() as session:
        await session.execute(delete(GoldenSQLExample))
        q_vectors = await embedder.aembed_documents([ex["question"] for ex in GOLDEN_EXAMPLES])
        for ex, vec in zip(GOLDEN_EXAMPLES, q_vectors, strict=True):
            session.add(GoldenSQLExample(**ex, embedding=vec))

        await session.execute(delete(EntityValueIndex))
        entity_sources = [
            ("leases", "tenant_name", select(Lease.tenant_name).distinct()),
            ("market_transactions", "brokerage_firm", select(MarketTransaction.brokerage_firm).distinct()),
            ("properties", "city", select(Property.city).distinct()),
        ]
        entity_rows: list[tuple[str, str, str]] = []
        for table_name, col_name, stmt in entity_sources:
            res = await session.execute(stmt)
            for (val,) in res.all():
                if val:
                    entity_rows.append((table_name, col_name, val))

        e_vectors = await embedder.aembed_documents([r[2] for r in entity_rows])
        for (tbl, col, val), vec in zip(entity_rows, e_vectors, strict=True):
            session.add(
                EntityValueIndex(table_name=tbl, column_name=col, canonical_value=val, embedding=vec)
            )

        await session.commit()
        print(f"Indexed {len(GOLDEN_EXAMPLES)} golden SQLs and {len(entity_rows)} canonical entities.")


if __name__ == "__main__":
    asyncio.run(index_knowledge())