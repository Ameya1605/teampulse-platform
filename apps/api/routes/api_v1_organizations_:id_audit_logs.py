# app/schemas/audit_log.py
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

class AuditLogBase(BaseModel):
    organization_id: int = Field(..., gt=0)
    actor_id: int = Field(..., gt=0)
    action: str = Field(..., max_length=255)
    ip_address: str = Field(..., max_length=45)

    model_config = {
        "from_attributes": True,
        "extra": "forbid",
    }

class AuditLogCreate(AuditLogBase):
    pass

class AuditLogRead(AuditLogBase):
    id: int
    created_at: datetime

    model_config = {
        "from_attributes": True,
    }

class AuditLogUpdate(BaseModel):
    action: Optional[str] = Field(None, max_length=255)
    ip_address: Optional[str] = Field(None, max_length=45)

    model_config = {
        "extra": "forbid",
    }

# app/dependencies/db.py
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base

DATABASE_URL = "postgresql+asyncpg://user:password@localhost:5432/teampulse"

engine = create_async_engine(DATABASE_URL, echo=False)
async_session = async_sessionmaker(engine, expire_on_commit=False)

Base = declarative_base()

async def get_db() -> AsyncSession:
    async with async_session() as session:
        yield session

# app/models/audit_log.py
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship

from ..dependencies.db import Base

class AuditLog(Base):
    __tablename__ = "audit_log"

    id = Column(Integer, primary_key=True, index=True)
    organization_id = Column(Integer, ForeignKey("organization.id", ondelete="CASCADE"), nullable=False, index=True)
    actor_id = Column(Integer, ForeignKey("user.id", ondelete="CASCADE"), nullable=False, index=True)
    action = Column(String(255), nullable=False)
    ip_address = Column(String(45), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    organization = relationship("Organization", back_populates="audit_logs")
    actor = relationship("User", back_populates="audit_logs")

# app/routers/audit_logs.py
from fastapi import APIRouter, Depends, HTTPException, status, Path, Query
from typing import List

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.exc import NoResultFound

from ..dependencies.db import get_db
from ..schemas.audit_log import AuditLogCreate, AuditLogRead, AuditLogUpdate
from ..models.audit_log import AuditLog

router = APIRouter(
    prefix="/api/v1/organizations/{org_id}/audit-logs",
    tags=["Audit Logs"],
    dependencies=[Depends(get_db)],
    responses={404: {"description": "Not found"}},
)

@router.get("/", response_model=List[AuditLogRead])
async def list_audit_logs(
    org_id: int = Path(..., gt=0),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """
    Retrieve a paginated list of audit logs for a specific organization.
    """
    stmt = (
        select(AuditLog)
        .where(AuditLog.organization_id == org_id)
        .offset(skip)
        .limit(limit)
    )
    result = await db.execute(stmt)
    logs = result.scalars().all()
    return logs

@router.post("/", response_model=AuditLogRead, status_code=status.HTTP_201_CREATED)
async def create_audit_log(
    org_id: int = Path(..., gt=0),
    payload: AuditLogCreate,
    db: AsyncSession = Depends(get_db),
):
    """
    Create a new audit log entry for the organization.
    """
    new_log = AuditLog(
        organization_id=org_id,
        actor_id=payload.actor_id,
        action=payload.action,
        ip_address=payload.ip_address,
    )
    db.add(new_log)
    await db.commit()
    await db.refresh(new_log)
    return new_log

@router.get("/{log_id}", response_model=AuditLogRead)
async def get_audit_log(
    org_id: int = Path(..., gt=0),
    log_id: int = Path(..., gt=0),
    db: AsyncSession = Depends(get_db),
):
    """
    Retrieve a single audit log by ID within the organization.
    """
    stmt = select(AuditLog).where(
        AuditLog.id == log_id,
        AuditLog.organization_id == org_id,
    )
    result = await db.execute(stmt)
    log = result.scalar_one_or_none()
    if not log:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Audit log not found")
    return log

@router.put("/{log_id}", response_model=AuditLogRead)
async def update_audit_log(
    org_id: int = Path(..., gt=0),
    log_id: int = Path(..., gt=0),
    payload: AuditLogUpdate,
    db: AsyncSession = Depends(get_db),
):
    """
    Update an existing audit log entry. Only action and ip_address are updatable.
    """
    stmt = select(AuditLog).where(
        AuditLog.id == log_id,
        AuditLog.organization_id == org_id,
    )
    result = await db.execute(stmt)
    log = result.scalar_one_or_none()
    if not log:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Audit log not found")

    if payload.action is not None:
        log.action = payload.action
    if payload.ip_address is not None:
        log.ip_address = payload.ip_address

    db.add(log)
    await db.commit()
    await db.refresh(log)
    return log

@router.delete("/{log_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_audit_log(
    org_id: int = Path(..., gt=0),
    log_id: int = Path(..., gt=0),
    db: AsyncSession = Depends(get_db),
):
    """
    Delete an audit log entry.
    """
    stmt = select(AuditLog).where(
        AuditLog.id == log_id,
        AuditLog.organization_id == org_id,
    )
    result = await db.execute(stmt)
    log = result.scalar_one_or_none()
    if not log:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Audit log not found")

    await db.delete(log)
    await db.commit()
    return

# app/main.py
from fastapi import FastAPI
from .routers import audit_logs

app = FastAPI(title="TeamPulse Platform API")

app.include_router(audit_logs.router)