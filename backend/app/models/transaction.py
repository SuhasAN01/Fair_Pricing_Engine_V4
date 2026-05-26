from datetime import datetime

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Transaction(Base):
    __tablename__ = "transactions"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    worker_id: Mapped[int] = mapped_column(ForeignKey("workers.id"), index=True)
    job_id: Mapped[int | None] = mapped_column(ForeignKey("jobs.id"), index=True)
    wage_paid: Mapped[float] = mapped_column(Float, nullable=False)
    payment_unit: Mapped[str] = mapped_column(String(50))
    complexity: Mapped[str | None] = mapped_column(String(50))
    urgency_level: Mapped[str | None] = mapped_column(String(50))
    distance_km: Mapped[float | None] = mapped_column(Float)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    worker: Mapped["Worker"] = relationship(back_populates="transactions")
    job: Mapped["Job | None"] = relationship(back_populates="transactions")
