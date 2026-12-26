from ..base import Base
from typing import Optional
from datetime import datetime, timezone
from sqlalchemy import String, Text, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

class Store(Base):
  __tablename__ = "stores"

  id: Mapped[int] = mapped_column(primary_key=True)
  name: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
  description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
  is_deleted: Mapped[bool] = mapped_column(default=False)
  deleted_at: Mapped[Optional[datetime]] = mapped_column(
    DateTime(True),
    nullable=True
  )
  created_at: Mapped[datetime] = mapped_column(
    DateTime(True),
    default=lambda: datetime.now(timezone.utc)
  )

  seller_id: Mapped[Optional[int]] = mapped_column(
    ForeignKey("users.id", ondelete="SET NULL"),
    nullable=True
  )

  products: Mapped[list["Product"]] = relationship( # type: ignore
    back_populates="store",
    cascade="all, delete-orphan"
  )
  categories: Mapped[list["Category"]] = relationship( # type: ignore
    back_populates="store",
    cascade="all, delete-orphan"
  )
  seller: Mapped["User"] = relationship(back_populates="stores") # type: ignore
  suppliers: Mapped[list["Supplier"]] = relationship( # type: ignore
    back_populates="store",
    cascade="all, delete-orphan"
  )
