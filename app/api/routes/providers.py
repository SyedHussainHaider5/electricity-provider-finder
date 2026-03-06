from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_db
from app.models.provider import Provider
from app.models.zip_code import ZipCode, ZipCodeProvider
from app.schemas.provider import ProvidersByZipMinimalResponse


router = APIRouter(prefix="/providers", tags=["providers"])


@router.get(
    "/{zip_code}",
    response_model=ProvidersByZipMinimalResponse,
    summary="Get electricity providers by ZIP code",
)
async def get_providers_by_zip(
    zip_code: str = Path(..., description="5-digit US ZIP code"),
    db: AsyncSession = Depends(get_db),
) -> ProvidersByZipMinimalResponse:
    """
    Return ZIP code, state, and a list of provider names for the given ZIP code.
    ZIP codes are validated as 5-digit numeric strings before querying.
    """

    if not (len(zip_code) == 5 and zip_code.isdigit()):
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="ZIP code must be a 5-digit numeric string.",
        )

    zip_stmt = select(ZipCode).where(ZipCode.zip_code == zip_code)
    zip_result = await db.execute(zip_stmt)
    zip_obj = zip_result.scalar_one_or_none()

    if zip_obj is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No providers found for ZIP code {zip_code}.",
        )

    zp_stmt = select(ZipCodeProvider.provider_id).where(
        ZipCodeProvider.zip_code_id == zip_obj.id
    )
    zp_result = await db.execute(zp_stmt)
    provider_ids = [row[0] for row in zp_result.all()]

    if not provider_ids:
        return ProvidersByZipMinimalResponse(
            zip_code=zip_obj.zip_code,
            state=zip_obj.state,
            provider_names=[],
        )

    # Load provider names only (no plans)
    providers_stmt = select(Provider.name).where(Provider.id.in_(provider_ids))
    providers_result = await db.execute(providers_stmt)
    names = list({row[0] for row in providers_result.all()})

    return ProvidersByZipMinimalResponse(
        zip_code=zip_obj.zip_code,
        state=zip_obj.state,
        provider_names=sorted(names),
    )

