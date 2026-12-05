
from datetime import datetime, timezone

from sqlalchemy import String, DateTime, JSON
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class AuditFinding(Base):

    __tablename__ = "audit_findings"

    id: Mapped[int] = mapped_column(
        primary_key=True,
        autoincrement=True
    )

    call_id: Mapped[str] = mapped_column(
        String(36),
        nullable=False,
        index=True
    )

    category: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    severity: Mapped[str] = mapped_column(
        String(20),
        nullable=False
    )

    evidence: Mapped[str] = mapped_column(
        String(1000),
        nullable=False
    )

    message: Mapped[str] = mapped_column(
        String(255),
        nullable=False
    )

class Call(Base):

    __tablename__ = "calls"

    call_id: Mapped[str] = mapped_column(
        String(36),
        primary_key=True
    )

    agent_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    session_id: Mapped[str] = mapped_column(
        String(100),
        nullable=False
    )

    payload_hash: Mapped[str] = mapped_column(
        String(64),
        nullable=False
    )

    payload: Mapped[dict] = mapped_column(
        JSON,
        nullable=False
    )

    received_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )
