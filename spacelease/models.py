"""SQLAlchemy 2.0 models for the demo space and lease module.

Business tables carry id, org_id, site_id, created_at, created_by,
updated_at and deleted_at (soft delete), following the platform convention.
"""

from __future__ import annotations

from datetime import UTC, date, datetime

from sqlalchemy import Date, DateTime, ForeignKey, Integer, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


def utcnow() -> datetime:
    return datetime.now(UTC)


class Base(DeclarativeBase):
    pass


class SiteScopedMixin:
    """Columns shared by every site-scoped business table."""

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    org_id: Mapped[str] = mapped_column(String(36), index=True)
    site_id: Mapped[str] = mapped_column(String(36), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    created_by: Mapped[str | None] = mapped_column(String(36))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow
    )
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class Site(Base):
    __tablename__ = "sites"

    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    org_id: Mapped[str] = mapped_column(String(36), index=True)
    name: Mapped[str] = mapped_column(String(80))
    code: Mapped[str] = mapped_column(String(16), unique=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    created_by: Mapped[str | None] = mapped_column(String(36))
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utcnow, onupdate=utcnow
    )
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class Staff(SiteScopedMixin, Base):
    __tablename__ = "staff"

    name: Mapped[str] = mapped_column(String(60))
    role: Mapped[str] = mapped_column(String(32), index=True)


class Unit(SiteScopedMixin, Base):
    __tablename__ = "units"

    code: Mapped[str] = mapped_column(String(20))
    name: Mapped[str] = mapped_column(String(60))
    floor: Mapped[str] = mapped_column(String(10))
    status: Mapped[str] = mapped_column(String(16), default="available")


class Workstation(SiteScopedMixin, Base):
    __tablename__ = "workstations"

    unit_id: Mapped[str] = mapped_column(ForeignKey("units.id"), index=True)
    code: Mapped[str] = mapped_column(String(20))
    status: Mapped[str] = mapped_column(String(16), default="available")
    capacity: Mapped[int] = mapped_column(Integer, default=1)


class Company(SiteScopedMixin, Base):
    __tablename__ = "companies"

    name: Mapped[str] = mapped_column(String(80))
    owner_consultant_id: Mapped[str | None] = mapped_column(String(36), index=True)
    member_manager_id: Mapped[str | None] = mapped_column(String(36), index=True)


class Lease(SiteScopedMixin, Base):
    __tablename__ = "leases"

    company_id: Mapped[str] = mapped_column(ForeignKey("companies.id"), index=True)
    workstation_id: Mapped[str] = mapped_column(ForeignKey("workstations.id"), index=True)
    status: Mapped[str] = mapped_column(String(16), default="draft")
    start_date: Mapped[date] = mapped_column(Date)
    end_date: Mapped[date] = mapped_column(Date)
    monthly_rent_cents: Mapped[int] = mapped_column(Integer, default=0)


class LeaseHistory(SiteScopedMixin, Base):
    __tablename__ = "lease_history"

    lease_id: Mapped[str] = mapped_column(ForeignKey("leases.id"), index=True)
    action: Mapped[str] = mapped_column(String(24))
    actor_staff_id: Mapped[str] = mapped_column(String(36))
    note: Mapped[str] = mapped_column(String(200), default="")
