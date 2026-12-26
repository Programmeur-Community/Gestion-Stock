from ..base import Base
from typing import Optional
from datetime import datetime, timezone
from sqlalchemy import DateTime, Text, String, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

class Category(Base):
  __tablename__ = "categories"

  id: Mapped[int] = mapped_column(primary_key=True)
  name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
  description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
  created_at: Mapped[datetime] = mapped_column(
    DateTime(True),
    default=lambda: datetime.now(timezone.utc)
  )

  store_id: Mapped[int] = mapped_column(
    ForeignKey("stores.id", ondelete="CASCADE")
  )

  products: Mapped[list["Product"]] = relationship(back_populates="category") # type: ignore
  store: Mapped["Store"] = relationship(back_populates="categories") # type: ignore
