from ..base import Base
from typing import Optional
from datetime import datetime, timezone
from decimal import Decimal
from sqlalchemy import String, Text, Numeric, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

class Product(Base):
  __tablename__ = "products"

  id: Mapped[int] = mapped_column(primary_key=True)
  name: Mapped[str] = mapped_column(String(150), nullable=False)
  description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
  reference: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
  purchase_price: Mapped[Decimal] = mapped_column(
    Numeric(precision=10, scale=2),
    nullable=False,
    default=Decimal("0.00")
  )
  selling_price: Mapped[Decimal] = mapped_column(
    Numeric(precision=10, scale=2),
    nullable=False,
    default=Decimal("0.00")
  )
  min_stock: Mapped[int] = mapped_column(nullable=False, default=0)
  restocking_target: Mapped[int] = mapped_column(nullable=False, default=0)
  is_deleted: Mapped[bool] = mapped_column(default=False)
  deleted_at: Mapped[Optional[datetime]] = mapped_column(
    DateTime(True),
    nullable=True
  )
  created_at: Mapped[datetime] = mapped_column(
    DateTime(True),
    default=lambda: datetime.now(timezone.utc)
  )

  category_id: Mapped[Optional[int]] = mapped_column(
    ForeignKey("categories.id", ondelete="SET NULL"),
    nullable=True
  )
  supplier_id: Mapped[Optional[int]] = mapped_column(
    ForeignKey("suppliers.id", ondelete="SET NULL"),
    nullable=True
  )
  store_id: Mapped[int] = mapped_column(
    ForeignKey("stores.id", ondelete="CASCADE")
  )

  category: Mapped["Category"] = relationship(back_populates="products") # type: ignore
  supplier: Mapped["Supplier"] = relationship(back_populates="products") # type: ignore
  store: Mapped["Store"] = relationship(back_populates="products") # type: ignore
  stock_movements: Mapped[list["StockMovement"]] = relationship( # type: ignore
    back_populates="product",
    cascade="all, delete-orphan"
  )
