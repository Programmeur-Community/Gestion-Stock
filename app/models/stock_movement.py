import enum
from ..base import Base
from typing import Optional
from datetime import datetime, timezone
from sqlalchemy import ForeignKey, Enum, String, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

class Movement(enum.Enum):
  IN = "in"
  OUT = "out"


class StockMovement(Base):
  __tablename__ = "stock_movements"

  id: Mapped[int] = mapped_column(primary_key=True)
  type: Mapped[str] = mapped_column(Enum(Movement), nullable=False)
  quantity: Mapped[int]
  reference: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)
  reason: Mapped[str]
  comment: Mapped[Optional[str]] = mapped_column(nullable=True)
  created_at: Mapped[datetime] = mapped_column(
    DateTime(True),
    default=lambda: datetime.now(timezone.utc)
  )
  
  product_id: Mapped[int] = mapped_column(
    ForeignKey("products.id", ondelete="CASCADE")
  )

  product: Mapped["Product"] = relationship(back_populates="stock_movements") # type: ignore
