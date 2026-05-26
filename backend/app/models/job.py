from datetime import datetime

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Job(Base):
    __tablename__ = "jobs"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    employer_id: Mapped[int | None] = mapped_column(ForeignKey("employers.id"), index=True)
    job_role_id: Mapped[int | None] = mapped_column(Integer)
    title: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    description: Mapped[str | None] = mapped_column(Text)
    payment_unit: Mapped[str] = mapped_column(String(50), default="per hour")
    offered_wage_min: Mapped[float] = mapped_column(Float, default=0)
    offered_wage_max: Mapped[float] = mapped_column(Float, default=0)
    required_skills: Mapped[str | None] = mapped_column(Text)
    urgency: Mapped[str | None] = mapped_column(String(50))
    computed_fair_wage: Mapped[float | None] = mapped_column(Float)
    inferred_skill_tier: Mapped[str | None] = mapped_column(String(50))
    wage_explanation: Mapped[str | None] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    employer: Mapped["Employer | None"] = relationship(back_populates="jobs")
    transactions: Mapped[list["Transaction"]] = relationship(back_populates="job")
    negotiations: Mapped[list["Negotiation"]] = relationship(back_populates="job")
