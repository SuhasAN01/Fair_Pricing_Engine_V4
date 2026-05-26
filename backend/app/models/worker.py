from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Worker(Base):
    __tablename__ = "workers"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    age: Mapped[int | None] = mapped_column(Integer)
    district: Mapped[str | None] = mapped_column(String(100), index=True)
    experience_years: Mapped[float] = mapped_column(Float, default=0)
    skill_tier: Mapped[str] = mapped_column(String(50), index=True)
    reputation_score: Mapped[float] = mapped_column(Float, default=3.0)
    profile_notes: Mapped[str | None] = mapped_column(String(2000))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    transactions: Mapped[list["Transaction"]] = relationship(back_populates="worker")
    negotiations: Mapped[list["Negotiation"]] = relationship(back_populates="worker")
