"""HTTP API for the demo space and lease module.

Every route is site-scoped: objects from another site are reported as
not found, never as forbidden, so object existence does not leak.
"""

from __future__ import annotations

import uuid
from datetime import date
from typing import Any, Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field, model_validator
from sqlalchemy import false, func, select, true
from sqlalchemy.orm import Session

from spacelease import demo_ids as ids
from spacelease.auth import Principal
from spacelease.deps import PrincipalDep, SessionDep, get_principal
from spacelease.errors import forbidden, not_found
from spacelease.models import Company, Lease, LeaseHistory, Unit, Workstation, utcnow
from spacelease.permissions import (
    LEASE_READ,
    LEASE_WRITE,
    SPACE_READ,
    SPACE_WRITE,
    require_capability,
)

router = APIRouter(
    prefix="/space",
    tags=["空间与租约"],
    dependencies=[Depends(get_principal)],
)

LeaseStatus = Literal["draft", "active", "expired"]
WorkstationStatus = Literal["available", "reserved", "occupied", "maintenance"]
UnitStatus = Literal["active", "inactive"]


class LeaseCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    company_id: str
    workstation_id: str
    start_date: date
    end_date: date
    monthly_rent_cents: int = Field(ge=0)

    @model_validator(mode="after")
    def _check_dates(self) -> LeaseCreate:
        if self.end_date <= self.start_date:
            raise ValueError("end_date 必须晚于 start_date")
        return self


class LeaseUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: LeaseStatus | None = None
    end_date: date | None = None
    monthly_rent_cents: int | None = Field(default=None, ge=0)

    @model_validator(mode="after")
    def _check_any_field(self) -> LeaseUpdate:
        if self.status is None and self.end_date is None and self.monthly_rent_cents is None:
            raise ValueError("至少提供一个可更新字段")
        return self


class WorkstationUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: WorkstationStatus | None = None
    capacity: int | None = Field(default=None, ge=0)

    @model_validator(mode="after")
    def _check_any_field(self) -> WorkstationUpdate:
        if self.status is None and self.capacity is None:
            raise ValueError("至少提供一个可更新字段")
        return self


class WorkstationCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    unit_id: str
    code: str = Field(min_length=1, max_length=20)
    status: WorkstationStatus = "available"
    capacity: int = Field(default=1, ge=0)


class UnitUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str | None = None
    status: UnitStatus | None = None

    @model_validator(mode="after")
    def _check_any_field(self) -> UnitUpdate:
        if self.name is None and self.status is None:
            raise ValueError("至少提供一个可更新字段")
        return self


def _workstation(row: Workstation) -> dict[str, Any]:
    return {
        "id": row.id,
        "site_id": row.site_id,
        "unit_id": row.unit_id,
        "code": row.code,
        "status": row.status,
        "capacity": row.capacity,
    }


def _unit(row: Unit) -> dict[str, Any]:
    return {
        "id": row.id,
        "site_id": row.site_id,
        "code": row.code,
        "name": row.name,
        "floor": row.floor,
        "status": row.status,
    }


def _lease(row: Lease) -> dict[str, Any]:
    return {
        "id": row.id,
        "site_id": row.site_id,
        "company_id": row.company_id,
        "workstation_id": row.workstation_id,
        "status": row.status,
        "start_date": row.start_date.isoformat(),
        "end_date": row.end_date.isoformat(),
        "monthly_rent_cents": row.monthly_rent_cents,
    }


def _history(row: LeaseHistory) -> dict[str, Any]:
    return {
        "id": row.id,
        "lease_id": row.lease_id,
        "action": row.action,
        "actor_staff_id": row.actor_staff_id,
        "note": row.note,
        "created_at": row.created_at.isoformat() if row.created_at else None,
    }


def _lease_scope(principal: Principal):
    """Row-level filter applied to every lease query for this caller."""
    if principal.role in {"ops_manager", "invest_manager"}:
        return true()
    if principal.role == "invest_consultant":
        companies = select(Company.id).where(Company.owner_consultant_id == principal.staff_id)
        return Lease.company_id.in_(companies)
    if principal.role == "member_manager":
        companies = select(Company.id).where(Company.member_manager_id == principal.staff_id)
        return Lease.company_id.in_(companies)
    return false()


def _find_workstation(session: Session, principal: Principal, workstation_id: str) -> Workstation:
    row = session.scalar(
        select(Workstation).where(
            Workstation.id == workstation_id,
            Workstation.site_id == principal.site_id,
            Workstation.deleted_at.is_(None),
        )
    )
    if row is None:
        raise not_found()
    return row


def _find_unit(session: Session, principal: Principal, unit_id: str) -> Unit:
    row = session.scalar(
        select(Unit).where(
            Unit.id == unit_id,
            Unit.site_id == principal.site_id,
            Unit.deleted_at.is_(None),
        )
    )
    if row is None:
        raise not_found()
    return row


def _find_lease(session: Session, principal: Principal, lease_id: str) -> Lease:
    row = session.scalar(
        select(Lease).where(
            Lease.id == lease_id,
            Lease.site_id == principal.site_id,
            Lease.deleted_at.is_(None),
            _lease_scope(principal),
        )
    )
    if row is None:
        raise not_found()
    return row


def _new_id() -> str:
    return str(uuid.uuid4())


@router.get("/workstations")
def list_workstations(principal: PrincipalDep, session: SessionDep) -> dict[str, Any]:
    require_capability(principal, SPACE_READ)
    rows = session.scalars(
        select(Workstation)
        .where(
            Workstation.site_id == principal.site_id,
            Workstation.deleted_at.is_(None),
        )
        .order_by(Workstation.code)
    ).all()
    return {"items": [_workstation(row) for row in rows], "total": len(rows)}


@router.get("/workstations/{workstation_id}")
def get_workstation(
    workstation_id: str, principal: PrincipalDep, session: SessionDep
) -> dict[str, Any]:
    require_capability(principal, SPACE_READ)
    return _workstation(_find_workstation(session, principal, workstation_id))


@router.post("/workstations")
def create_workstation(
    payload: WorkstationCreate, principal: PrincipalDep, session: SessionDep
) -> dict[str, Any]:
    require_capability(principal, SPACE_WRITE)
    unit = _find_unit(session, principal, payload.unit_id)
    duplicate = session.scalar(
        select(Workstation).where(
            Workstation.site_id == principal.site_id,
            Workstation.code == payload.code,
            Workstation.deleted_at.is_(None),
        )
    )
    if duplicate is not None:
        raise HTTPException(status_code=409, detail={"code": "WORKSTATION_CODE_EXISTS"})
    workstation = Workstation(
        id=_new_id(),
        org_id=ids.ORG_ID,
        site_id=principal.site_id,
        unit_id=unit.id,
        code=payload.code,
        status=payload.status,
        capacity=payload.capacity,
        created_by=principal.staff_id,
    )
    session.add(workstation)
    session.commit()
    return _workstation(workstation)


@router.patch("/workstations/{workstation_id}")
def update_workstation(
    workstation_id: str,
    payload: WorkstationUpdate,
    principal: PrincipalDep,
    session: SessionDep,
) -> dict[str, Any]:
    require_capability(principal, SPACE_WRITE)
    row = _find_workstation(session, principal, workstation_id)
    if payload.status is not None:
        row.status = payload.status
    if payload.capacity is not None:
        row.capacity = payload.capacity
    row.updated_at = utcnow()
    session.commit()
    return _workstation(row)


@router.get("/leases")
def list_leases(principal: PrincipalDep, session: SessionDep) -> dict[str, Any]:
    require_capability(principal, LEASE_READ)
    rows = session.scalars(
        select(Lease)
        .where(
            Lease.site_id == principal.site_id,
            Lease.deleted_at.is_(None),
            _lease_scope(principal),
        )
        .order_by(Lease.start_date.desc(), Lease.id)
    ).all()
    return {"items": [_lease(row) for row in rows], "total": len(rows)}


@router.get("/leases/{lease_id}")
def get_lease(lease_id: str, principal: PrincipalDep, session: SessionDep) -> dict[str, Any]:
    require_capability(principal, LEASE_READ)
    return _lease(_find_lease(session, principal, lease_id))


@router.post("/leases")
def create_lease(
    payload: LeaseCreate, principal: PrincipalDep, session: SessionDep
) -> dict[str, Any]:
    require_capability(principal, LEASE_WRITE)
    company = session.scalar(
        select(Company).where(
            Company.id == payload.company_id,
            Company.site_id == principal.site_id,
            Company.deleted_at.is_(None),
        )
    )
    if company is None:
        raise not_found()
    workstation = _find_workstation(session, principal, payload.workstation_id)
    active = session.scalar(
        select(Lease).where(
            Lease.workstation_id == workstation.id,
            Lease.site_id == principal.site_id,
            Lease.status == "active",
            Lease.deleted_at.is_(None),
        )
    )
    if active is not None:
        raise HTTPException(status_code=409, detail={"code": "WORKSTATION_OCCUPIED"})

    lease = Lease(
        id=_new_id(),
        org_id=ids.ORG_ID,
        site_id=principal.site_id,
        company_id=company.id,
        workstation_id=workstation.id,
        status="draft",
        start_date=payload.start_date,
        end_date=payload.end_date,
        monthly_rent_cents=payload.monthly_rent_cents,
        created_by=principal.staff_id,
    )
    session.add(lease)
    session.add(
        LeaseHistory(
            id=_new_id(),
            org_id=ids.ORG_ID,
            site_id=principal.site_id,
            lease_id=lease.id,
            action="created",
            actor_staff_id=principal.staff_id,
            note="通过接口创建",
            created_by=principal.staff_id,
        )
    )
    session.commit()
    return _lease(lease)


@router.patch("/leases/{lease_id}")
def update_lease(
    lease_id: str,
    payload: LeaseUpdate,
    principal: PrincipalDep,
    session: SessionDep,
) -> dict[str, Any]:
    require_capability(principal, LEASE_WRITE)
    lease = _find_lease(session, principal, lease_id)
    changes: list[str] = []
    if payload.status is not None:
        lease.status = payload.status
        changes.append("status")
    if payload.end_date is not None:
        if payload.end_date <= lease.start_date:
            raise HTTPException(
                status_code=422,
                detail={"code": "INVALID_DATE_RANGE"},
            )
        lease.end_date = payload.end_date
        changes.append("end_date")
    if payload.monthly_rent_cents is not None:
        lease.monthly_rent_cents = payload.monthly_rent_cents
        changes.append("monthly_rent_cents")
    lease.updated_at = utcnow()
    session.add(
        LeaseHistory(
            id=_new_id(),
            org_id=ids.ORG_ID,
            site_id=principal.site_id,
            lease_id=lease.id,
            action="updated",
            actor_staff_id=principal.staff_id,
            note="、".join(changes),
            created_by=principal.staff_id,
        )
    )
    session.commit()
    return _lease(lease)


@router.delete("/leases/{lease_id}")
def delete_lease(lease_id: str, principal: PrincipalDep, session: SessionDep) -> dict[str, Any]:
    require_capability(principal, LEASE_WRITE)
    lease = _find_lease(session, principal, lease_id)
    lease.deleted_at = utcnow()
    lease.updated_at = utcnow()
    session.add(
        LeaseHistory(
            id=_new_id(),
            org_id=ids.ORG_ID,
            site_id=principal.site_id,
            lease_id=lease.id,
            action="deleted",
            actor_staff_id=principal.staff_id,
            note="软删除",
            created_by=principal.staff_id,
        )
    )
    session.commit()
    return {"id": lease.id, "deleted": True}


@router.get("/leases/{lease_id}/history")
def get_lease_history(
    lease_id: str, principal: PrincipalDep, session: SessionDep
) -> dict[str, Any]:
    require_capability(principal, LEASE_READ)
    lease = _find_lease(session, principal, lease_id)
    rows = session.scalars(
        select(LeaseHistory)
        .where(
            LeaseHistory.lease_id == lease.id,
            LeaseHistory.site_id == principal.site_id,
            LeaseHistory.deleted_at.is_(None),
        )
        .order_by(LeaseHistory.created_at)
    ).all()
    return {"items": [_history(row) for row in rows], "total": len(rows)}


@router.get("/occupancy")
def get_occupancy(principal: PrincipalDep, session: SessionDep) -> dict[str, Any]:
    require_capability(principal, SPACE_READ)
    rows = session.execute(
        select(Workstation.status, func.count(Workstation.id))
        .where(
            Workstation.site_id == principal.site_id,
            Workstation.deleted_at.is_(None),
        )
        .group_by(Workstation.status)
        .order_by(Workstation.status)
    ).all()
    items = [{"status": status, "count": int(count)} for status, count in rows]
    return {"items": items, "total": sum(item["count"] for item in items)}


@router.get("/units")
def list_units(principal: PrincipalDep, session: SessionDep) -> dict[str, Any]:
    require_capability(principal, SPACE_READ)
    rows = session.scalars(
        select(Unit)
        .where(
            Unit.site_id == principal.site_id,
            Unit.deleted_at.is_(None),
        )
        .order_by(Unit.code)
    ).all()
    return {"items": [_unit(row) for row in rows], "total": len(rows)}


@router.patch("/units/{unit_id}")
def update_unit(
    unit_id: str,
    payload: UnitUpdate,
    principal: PrincipalDep,
    session: SessionDep,
) -> dict[str, Any]:
    require_capability(principal, SPACE_WRITE)
    row = _find_unit(session, principal, unit_id)
    if payload.name is not None:
        row.name = payload.name
    if payload.status is not None:
        row.status = payload.status
    row.updated_at = utcnow()
    session.commit()
    return _unit(row)


def _unused() -> None:
    raise forbidden()
