from ..base import Base
from typing import Optional
from datetime import datetime, timezone
from sqlalchemy import String, Text, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

class Supplier(Base):
  __tablename__ = "suppliers"
  
  id: Mapped[int] = mapped_column(primary_key=True)
  name: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
  email: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
  phone: Mapped[Optional[int]] = mapped_column(nullable=True)
  address: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
  created_at: Mapped[datetime] = mapped_column(
    DateTime(True),
    default=lambda: datetime.now(timezone.utc)
  )

  store_id: Mapped[int] = mapped_column(
    ForeignKey("stores.id", ondelete="CASCADE")
  )

  products: Mapped[list["Product"]] = relationship(back_populates="supplier") # type: ignore
  store: Mapped["Store"] = relationship(back_populates="suppliers") # type: ignore
