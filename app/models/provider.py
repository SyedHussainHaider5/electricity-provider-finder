from sqlalchemy import Float, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class Provider(Base):
    """Electricity provider company."""

    __tablename__ = "providers"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    website: Mapped[str | None] = mapped_column(String(255), nullable=True)
    customer_service_phone: Mapped[str | None] = mapped_column(String(50), nullable=True)

    plans: Mapped[list["ProviderPlan"]] = relationship(
        "ProviderPlan",
        back_populates="provider",
        cascade="all, delete-orphan",
    )
    zip_codes: Mapped[list["ZipCodeProvider"]] = relationship(
        "ZipCodeProvider",
        back_populates="provider_rel",
        cascade="all, delete-orphan",
    )


class ProviderPlan(Base):
    """Provider rate/plan details."""

    __tablename__ = "provider_plans"

    id: Mapped[int] = mapped_column(primary_key=True)
    provider_id: Mapped[int] = mapped_column(
        ForeignKey("providers.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    rate_cents_per_kwh: Mapped[float | None] = mapped_column(Float, nullable=True)
    contract_length_months: Mapped[int | None] = mapped_column(nullable=True)
    renewable_percentage: Mapped[float | None] = mapped_column(Float, nullable=True)

    provider: Mapped["Provider"] = relationship("Provider", back_populates="plans")

