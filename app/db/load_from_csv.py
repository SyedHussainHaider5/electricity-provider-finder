"""
Utilities for loading electricity provider data from a CSV file into PostgreSQL.

Usage (from project root):

    python -m app.db.load_from_csv --path data/providers.csv

Expected CSV header (you can adjust the script if your columns are different):

    zip,eiaid,utility_name,state,service_type,ownership,comm_rate,ind_rate,res_rate

Rows may omit plan-related columns if you only have provider-level data.
"""

from __future__ import annotations

import argparse
import asyncio
import csv
from pathlib import Path
from typing import Any, Dict, Optional

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import AsyncSessionLocal
from app.models.provider import Provider, ProviderPlan
from app.models.zip_code import ZipCode, ZipCodeProvider


def _to_optional_int(value: str | None) -> Optional[int]:
    if value is None or value == "":
        return None
    return int(value)


def _to_optional_float(value: str | None) -> Optional[float]:
    if value is None or value == "":
        return None
    return float(value)


async def get_or_create_zip(
    session: AsyncSession, zip_code: str, city: str | None, state: str | None
) -> ZipCode:
    """Get existing ZipCode or create a new one."""

    result = await session.execute(
        select(ZipCode).where(ZipCode.zip_code == zip_code)
    )
    obj = result.scalar_one_or_none()
    if obj:
        return obj

    obj = ZipCode(zip_code=zip_code, city=city, state=state)
    session.add(obj)
    await session.flush()
    return obj


async def get_or_create_provider(
    session: AsyncSession,
    name: str,
    website: str | None,
    customer_service_phone: str | None,
) -> Provider:
    """Get existing Provider or create a new one."""

    result = await session.execute(select(Provider).where(Provider.name == name))
    obj = result.scalar_one_or_none()
    if obj:
        return obj

    obj = Provider(
        name=name,
        website=website,
        customer_service_phone=customer_service_phone,
    )
    session.add(obj)
    await session.flush()
    return obj


async def ensure_zip_provider_link(
    session: AsyncSession,
    zip_obj: ZipCode,
    provider_obj: Provider,
) -> None:
    """Ensure there is a ZipCodeProvider link between given ZIP and provider."""

    result = await session.execute(
        select(ZipCodeProvider).where(
            ZipCodeProvider.zip_code_id == zip_obj.id,
            ZipCodeProvider.provider_id == provider_obj.id,
        )
    )
    link = result.scalar_one_or_none()
    if link:
        return

    link = ZipCodeProvider(zip_code_id=zip_obj.id, provider_id=provider_obj.id)
    session.add(link)


async def create_plan_if_present(
    session: AsyncSession,
    provider_obj: Provider,
    row: Dict[str, Any],
) -> None:
    """
    Create a ProviderPlan if plan fields are present in the CSV row.

    If no usable service_type is provided, the function does nothing.
    """

    # Use service_type from your CSV as the plan name
    plan_name = (row.get("service_type") or "").strip()
    if not plan_name:
        return

    # Use ownership as a simple description, and residential rate as the plan rate
    description = (row.get("ownership") or "").strip() or None
    rate = _to_optional_float(row.get("res_rate"))
    contract_length = None
    renewable = None

    plan = ProviderPlan(
        provider_id=provider_obj.id,
        name=plan_name,
        description=description,
        rate_cents_per_kwh=rate,
        contract_length_months=contract_length,
        renewable_percentage=renewable,
    )
    session.add(plan)


async def load_csv(path: Path) -> None:
    """
    Load provider data from a CSV file into the database.

    The script is idempotent for ZIP codes, providers, and links
    (it will not duplicate them), but it will insert a new plan row
    for each CSV line that includes a plan.
    """

    async with AsyncSessionLocal() as session:
        with path.open(newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            count = 0
            async with session.begin():
                for row in reader:
                    # Your CSV uses 'zip' instead of 'zip_code'
                    zip_code = (row.get("zip") or "").strip()
                    if not zip_code:
                        continue

                    # City is not present in your CSV, set to None
                    city = None
                    state = (row.get("state") or "").strip() or None
                    # Your CSV uses 'utility_name' instead of 'provider_name'
                    provider_name = (row.get("utility_name") or "").strip()
                    if not provider_name:
                        continue

                    # Website and phone are not present in your CSV
                    website = None
                    phone = None

                    zip_obj = await get_or_create_zip(session, zip_code, city, state)
                    provider_obj = await get_or_create_provider(
                        session, provider_name, website, phone
                    )
                    await ensure_zip_provider_link(session, zip_obj, provider_obj)
                    await create_plan_if_present(session, provider_obj, row)

                    count += 1

        await session.commit()
        print(f"Imported {count} CSV rows.")


def parse_args() -> argparse.Namespace:
    """Parse CLI arguments."""

    parser = argparse.ArgumentParser(
        description="Load electricity provider data from a CSV file into PostgreSQL."
    )
    parser.add_argument(
        "--path",
        type=str,
        required=True,
        help="Path to the CSV file to load.",
    )
    return parser.parse_args()


def main() -> None:
    """CLI entrypoint."""

    args = parse_args()
    csv_path = Path(args.path)
    if not csv_path.is_file():
        raise SystemExit(f"CSV file not found: {csv_path}")

    asyncio.run(load_csv(csv_path))


if __name__ == "__main__":
    main()

