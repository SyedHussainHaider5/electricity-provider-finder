from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class ZipCode(Base):
    """Represents a US ZIP code service area."""

    __tablename__ = "zip_codes"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    zip_code: Mapped[str] = mapped_column(String(10), unique=True, index=True)
    city: Mapped[str | None] = mapped_column(String(100), nullable=True)
    state: Mapped[str | None] = mapped_column(String(2), nullable=True)

    providers: Mapped[list["ZipCodeProvider"]] = relationship(
        "ZipCodeProvider",
        back_populates="zip_code_rel",
        cascade="all, delete-orphan",
    )


class ZipCodeProvider(Base):
    """Association between ZIP codes and providers (many-to-many)."""

    __tablename__ = "zip_code_providers"

    id: Mapped[int] = mapped_column(primary_key=True)
    zip_code_id: Mapped[int] = mapped_column(
        ForeignKey("zip_codes.id", ondelete="CASCADE"),
        nullable=False,
    )
    provider_id: Mapped[int] = mapped_column(
        ForeignKey("providers.id", ondelete="CASCADE"),
        nullable=False,
    )

    zip_code_rel: Mapped["ZipCode"] = relationship("ZipCode", back_populates="providers")
    provider_rel: Mapped["Provider"] = relationship("Provider", back_populates="zip_codes")

