from typing import Optional

from pydantic import BaseModel, HttpUrl, field_validator


class ProviderPlanBase(BaseModel):
    """Shared fields for provider plans."""

    name: str
    description: Optional[str] = None
    rate_cents_per_kwh: Optional[float] = None
    contract_length_months: Optional[int] = None
    renewable_percentage: Optional[float] = None

    @field_validator("renewable_percentage")
    @classmethod
    def validate_renewable_percentage(cls, v: Optional[float]) -> Optional[float]:
        if v is not None and not (0.0 <= v <= 100.0):
            raise ValueError("renewable_percentage must be between 0 and 100")
        return v


class ProviderPlan(ProviderPlanBase):
    """Read model for provider plans."""

    id: int

    class Config:
        from_attributes = True


class ProviderBase(BaseModel):
    """Shared fields for providers."""

    name: str
    website: Optional[HttpUrl] = None
    customer_service_phone: Optional[str] = None


class Provider(ProviderBase):
    """Read model for providers with nested plans."""

    id: int
    plans: list[ProviderPlan] = []

    class Config:
        from_attributes = True


class ProvidersByZipResponse(BaseModel):
    """Response schema for providers for a given ZIP code."""

    zip_code: str
    city: Optional[str] = None
    state: Optional[str] = None
    providers: list[Provider]


class ProvidersByZipMinimalResponse(BaseModel):
    """Minimal response: ZIP code, state, and list of provider names only."""

    zip_code: str
    state: Optional[str] = None
    provider_names: list[str]

