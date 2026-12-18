import asyncio
from datetime import date
from decimal import Decimal

from sqlalchemy import text

from src.domain.enums import (
    AssetType,
    BuildingClass,
    ESGCertification,
    LeaseStatus,
    LeaseType,
)
from src.infrastructure.db.model import Base, Lease, MarketTransaction, Property
from src.infrastructure.db.session import admin_engine, admin_session_factory


async def seed() -> None:
    async with admin_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
        await conn.execute(
            text("GRANT SELECT ON properties, leases, market_transactions TO cre_ro_user;")
        )

    async with admin_session_factory() as session:
        existing = await session.execute(text("SELECT COUNT(*) FROM properties"))
        if existing.scalar_one() > 0:
            print("CRE portfolio already seeded. Skipping.")
            return

        props = [
            Property(
                property_code="NYC-OFF-001", name="One Vanderbilt Annex",
                asset_type=AssetType.OFFICE, building_class=BuildingClass.CLASS_A,
                city="New York", state="NY", region="Northeast",
                total_sqft=620_000, occupancy_rate=Decimal("94.50"),
                year_built=2020, esg_cert=ESGCertification.LEED_PLATINUM,
            ),
            Property(
                property_code="DAL-IND-002", name="DFW Logistics Hub IV",
                asset_type=AssetType.INDUSTRIAL, building_class=BuildingClass.CLASS_A,
                city="Dallas", state="TX", region="South",
                total_sqft=1_150_000, occupancy_rate=Decimal("98.20"),
                year_built=2022, esg_cert=ESGCertification.ENERGY_STAR,
            ),
            Property(
                property_code="CHI-OFF-003", name="Wacker Drive Plaza",
                asset_type=AssetType.OFFICE, building_class=BuildingClass.CLASS_B,
                city="Chicago", state="IL", region="Midwest",
                total_sqft=410_000, occupancy_rate=Decimal("78.40"),
                year_built=1998, esg_cert=ESGCertification.LEED_GOLD,
            ),
            Property(
                property_code="AUS-MFM-004", name="Domain Residences",
                asset_type=AssetType.MULTI_FAMILY, building_class=BuildingClass.CLASS_A,
                city="Austin", state="TX", region="South",
                total_sqft=340_000, occupancy_rate=Decimal("95.10"),
                year_built=2021, esg_cert=ESGCertification.WELL,
            ),
            Property(
                property_code="SFO-RET-005", name="Embarcadero Promenade",
                asset_type=AssetType.RETAIL, building_class=BuildingClass.CLASS_B,
                city="San Francisco", state="CA", region="West",
                total_sqft=185_000, occupancy_rate=Decimal("82.00"),
                year_built=2006, esg_cert=ESGCertification.NONE,
            ),
            Property(
                property_code="ATL-IND-006", name="Peachtree Distribution Center",
                asset_type=AssetType.INDUSTRIAL, building_class=BuildingClass.CLASS_B,
                city="Atlanta", state="GA", region="South",
                total_sqft=780_000, occupancy_rate=Decimal("91.80"),
                year_built=2015, esg_cert=ESGCertification.ENERGY_STAR,
            ),
        ]
        session.add_all(props)
        await session.flush()

        leases = [
            Lease(
                property_id=props[0].id, tenant_name="Apex Capital Partners",
                tenant_industry="Financial Services", lease_type=LeaseType.FULL_SERVICE_GROSS,
                lease_status=LeaseStatus.ACTIVE, leased_sqft=240_000,
                annual_rent_usd=Decimal("2640000.00"),
                start_date=date(2021, 1, 1), end_date=date(2031, 12, 31),
            ),
            Lease(
                property_id=props[1].id, tenant_name="GlobalFreight Fulfillment Inc.",
                tenant_industry="Logistics", lease_type=LeaseType.TRIPLE_NET,
                lease_status=LeaseStatus.ACTIVE, leased_sqft=850_000,
                annual_rent_usd=Decimal("10625000.00"),
                start_date=date(2022, 6, 1), end_date=date(2032, 5, 31),
            ),
            Lease(
                property_id=props[2].id, tenant_name="Midwest Legal Group LLP",
                tenant_industry="Legal", lease_type=LeaseType.MODIFIED_GROSS,
                lease_status=LeaseStatus.EXPIRING_SOON, leased_sqft=115_000,
                annual_rent_usd=Decimal("4830000.00"),
                start_date=date(2017, 4, 1), end_date=date(2027, 3, 31),
            ),
            Lease(
                property_id=props[4].id, tenant_name="Pacific Artisan Grocers",
                tenant_industry="Retail", lease_type=LeaseType.TRIPLE_NET,
                lease_status=LeaseStatus.EXPIRED, leased_sqft=45_000,
                annual_rent_usd=Decimal("2475000.00"),
                start_date=date(2016, 1, 1), end_date=date(2025, 12, 31),
            ),
            Lease(
                property_id=props[5].id, tenant_name="Sunbelt Cold Storage LLC",
                tenant_industry="Logistics", lease_type=LeaseType.TRIPLE_NET,
                lease_status=LeaseStatus.ACTIVE, leased_sqft=420_000,
                annual_rent_usd=Decimal("5250000.00"),
                start_date=date(2023, 1, 1), end_date=date(2033, 12, 31),
            ),
        ]

        txns = [
            MarketTransaction(
                property_id=props[0].id, sale_date=date(2024, 9, 15),
                sale_price_usd=Decimal("682000000.00"), price_per_sqft=Decimal("1100.00"),
                cap_rate=Decimal("5.15"), buyer_name="Blackstone Real Estate",
                seller_name="Brookfield Properties", brokerage_firm="CBRE Group, Inc.",
            ),
            MarketTransaction(
                property_id=props[1].id, sale_date=date(2025, 2, 10),
                sale_price_usd=Decimal("207000000.00"), price_per_sqft=Decimal("180.00"),
                cap_rate=Decimal("5.65"), buyer_name="Prologis Industrial Fund",
                seller_name="Sunbelt Logistics REIT", brokerage_firm="JLL (Jones Lang LaSalle)",
            ),
            MarketTransaction(
                property_id=props[2].id, sale_date=date(2025, 8, 22),
                sale_price_usd=Decimal("114800000.00"), price_per_sqft=Decimal("280.00"),
                cap_rate=Decimal("7.40"), buyer_name="Hines Value-Add Fund",
                seller_name="Great Lakes Asset Mgmt", brokerage_firm="Cushman & Wakefield",
            ),
            MarketTransaction(
                property_id=props[3].id, sale_date=date(2026, 1, 18),
                sale_price_usd=Decimal("153000000.00"), price_per_sqft=Decimal("450.00"),
                cap_rate=Decimal("5.30"), buyer_name="Greystar Institutional",
                seller_name="Lone Star Residential", brokerage_firm="CBRE Group, Inc.",
            ),
            MarketTransaction(
                property_id=props[5].id, sale_date=date(2026, 6, 12),
                sale_price_usd=Decimal("124800000.00"), price_per_sqft=Decimal("160.00"),
                cap_rate=Decimal("6.10"), buyer_name="Link Logistics",
                seller_name="Southeast Industrial Partners", brokerage_firm="CBRE Group, Inc.",
            ),
        ]

        session.add_all(leases + txns)
        await session.commit()
        print("Seeded CRE portfolio and granted SELECT privileges to cre_ro_user.")


if __name__ == "__main__":
    asyncio.run(seed())