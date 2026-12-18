import uuid
from datetime import date
from decimal import Decimal

from pgvector.sqlalchemy import Vector
from sqlalchemy import (
    Date,
    Enum as SAEnum,
    ForeignKey,
    Index,
    Integer,
    Numeric,
    SmallInteger,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.ext.asyncio import AsyncAttrs
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from src.domain.enums import (
    AssetType,
    BuildingClass,
    ESGCertification,
    LeaseStatus,
    LeaseType,
)
from src.infrastructure.config import settings


class Base(AsyncAttrs, DeclarativeBase):
    pass


# ---------------------------------------------------------------------------
# 1. Commercial Real Estate Domain Tables (Queryable by cre_ro_user)
# ---------------------------------------------------------------------------
class Property(Base):
    __tablename__ = "properties"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    property_code: Mapped[str] = mapped_column(String(32), unique=True, index=True, nullable=False)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    asset_type: Mapped[AssetType] = mapped_column(
        SAEnum(AssetType, name="asset_type_enum"), index=True, nullable=False
    )
    building_class: Mapped[BuildingClass] = mapped_column(
        SAEnum(BuildingClass, name="building_class_enum"), index=True, nullable=False
    )
    city: Mapped[str] = mapped_column(String(80), index=True, nullable=False)
    state: Mapped[str] = mapped_column(String(2), index=True, nullable=False)
    region: Mapped[str] = mapped_column(String(40), index=True, nullable=False)
    total_sqft: Mapped[int] = mapped_column(Integer, nullable=False)
    occupancy_rate: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    year_built: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    esg_cert: Mapped[ESGCertification] = mapped_column(
        SAEnum(ESGCertification, name="esg_cert_enum"), default=ESGCertification.NONE, nullable=False
    )

    leases: Mapped[list["Lease"]] = relationship(back_populates="property", cascade="all, delete-orphan")
    transactions: Mapped[list["MarketTransaction"]] = relationship(
        back_populates="property", cascade="all, delete-orphan"
    )


class Lease(Base):
    __tablename__ = "leases"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    property_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("properties.id", ondelete="CASCADE"), index=True, nullable=False
    )
    tenant_name: Mapped[str] = mapped_column(String(160), index=True, nullable=False)
    lease_type: Mapped[LeaseType] = mapped_column(
        SAEnum(LeaseType, name="lease_type_enum"), nullable=False
    )
    lease_status: Mapped[LeaseStatus] = mapped_column(
        SAEnum(LeaseStatus, name="lease_status_enum"), index=True, nullable=False
    )
    leased_sqft: Mapped[int] = mapped_column(Integer, nullable=False)
    annual_rent_usd: Mapped[Decimal] = mapped_column(Numeric(14, 2), nullable=False)
    start_date: Mapped[date] = mapped_column(Date, nullable=False)
    end_date: Mapped[date] = mapped_column(Date, index=True, nullable=False)

    property: Mapped["Property"] = relationship(back_populates="leases")


class MarketTransaction(Base):
    __tablename__ = "market_transactions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    property_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True), ForeignKey("properties.id", ondelete="CASCADE"), index=True, nullable=False
    )
    sale_date: Mapped[date] = mapped_column(Date, index=True, nullable=False)
    sale_price_usd: Mapped[Decimal] = mapped_column(Numeric(15, 2), nullable=False)
    price_per_sqft: Mapped[Decimal] = mapped_column(Numeric(10, 2), nullable=False)
    cap_rate: Mapped[Decimal] = mapped_column(Numeric(5, 2), nullable=False)
    buyer_name: Mapped[str] = mapped_column(String(160), nullable=False)
    seller_name: Mapped[str] = mapped_column(String(160), nullable=False)
    brokerage_firm: Mapped[str] = mapped_column(String(120), index=True, nullable=False)

    property: Mapped["Property"] = relationship(back_populates="transactions")


# ---------------------------------------------------------------------------
# 2. pgvector RAG Knowledge Tables (Internal Only - NOT granted to cre_ro_user)
# ---------------------------------------------------------------------------
class GoldenSQLExample(Base):
    __tablename__ = "golden_sql_examples"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    question: Mapped[str] = mapped_column(Text, nullable=False)
    sql_query: Mapped[str] = mapped_column(Text, nullable=False)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    embedding: Mapped[list[float]] = mapped_column(Vector(settings.embedding_dim), nullable=False)

    __table_args__ = (
        Index(
            "ix_golden_sql_embedding_hnsw",
            "embedding",
            postgresql_using="hnsw",
            postgresql_ops={"embedding": "vector_cosine_ops"},
        ),
    )


class EntityValueIndex(Base):
    __tablename__ = "entity_value_index"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    table_name: Mapped[str] = mapped_column(String(64), nullable=False)
    column_name: Mapped[str] = mapped_column(String(64), nullable=False)
    canonical_value: Mapped[str] = mapped_column(String(160), nullable=False)
    embedding: Mapped[list[float]] = mapped_column(Vector(settings.embedding_dim), nullable=False)

    __table_args__ = (
        Index(
            "ix_entity_val_embedding_hnsw",
            "embedding",
            postgresql_using="hnsw",
            postgresql_ops={"embedding": "vector_cosine_ops"},
        ),
    )