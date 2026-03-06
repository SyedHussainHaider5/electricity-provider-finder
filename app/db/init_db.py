"""
Database initialization and seeding utilities.

Run with:
    python -m app.db.init_db
"""

import asyncio

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import AsyncSessionLocal, Base, engine
from app.models.provider import Provider, ProviderPlan
from app.models.zip_code import ZipCode, ZipCodeProvider


async def create_tables() -> None:
    """Create all database tables based on SQLAlchemy models."""

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def seed_sample_data(session: AsyncSession) -> None:
    """
    Seed the database with some sample ZIP codes, providers, and plans.

    This data is intended only for local testing and demonstration.
    """

    # Avoid reseeding if providers already exist
    result = await session.execute(select(func.count()).select_from(Provider))
    existing = result.scalar_one()
    if existing and existing > 0:
        return

    zip_77001 = ZipCode(zip_code="77001", city="Houston", state="TX")
    zip_75201 = ZipCode(zip_code="75201", city="Dallas", state="TX")
    zip_10001 = ZipCode(zip_code="10001", city="New York", state="NY")

    provider_a = Provider(
        name="Lone Star Electric",
        website="https://www.lonestarelectric.example.com",
        customer_service_phone="+1-800-000-0001",
    )
    provider_b = Provider(
        name="Green Energy Co",
        website="https://www.greenenergy.example.com",
        customer_service_phone="+1-800-000-0002",
    )

    plan_a1 = ProviderPlan(
        name="Fixed 12",
        description="12-month fixed rate plan.",
        rate_cents_per_kwh=11.5,
        contract_length_months=12,
        renewable_percentage=20.0,
    )
    plan_a2 = ProviderPlan(
        name="Variable Saver",
        description="Month-to-month variable rate.",
        rate_cents_per_kwh=10.2,
        contract_length_months=None,
        renewable_percentage=10.0,
    )
    plan_b1 = ProviderPlan(
        name="Green 24",
        description="24-month 100% renewable plan.",
        rate_cents_per_kwh=12.8,
        contract_length_months=24,
        renewable_percentage=100.0,
    )

    provider_a.plans.extend([plan_a1, plan_a2])
    provider_b.plans.append(plan_b1)

    session.add_all([zip_77001, zip_75201, zip_10001, provider_a, provider_b])
    await session.flush()

    # Link ZIPs to providers
    links = [
        ZipCodeProvider(zip_code_id=zip_77001.id, provider_id=provider_a.id),
        ZipCodeProvider(zip_code_id=zip_77001.id, provider_id=provider_b.id),
        ZipCodeProvider(zip_code_id=zip_75201.id, provider_id=provider_a.id),
        ZipCodeProvider(zip_code_id=zip_10001.id, provider_id=provider_b.id),
    ]
    session.add_all(links)

    await session.commit()


async def init_db() -> None:
    """Create tables and seed sample data."""

    try:
        await create_tables()
        async with AsyncSessionLocal() as session:
            await seed_sample_data(session)
        print("Database initialized successfully.")
    finally:
        # Close the engine so connections are disposed before the event loop exits
        # (avoids "Event loop is closed" on Windows)
        await engine.dispose()


def main() -> None:
    """Entrypoint for running from the command line."""

    asyncio.run(init_db())


if __name__ == "__main__":
    main()

