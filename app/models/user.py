from ..base import Base
from typing import Optional
from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship
from flask_security.models import fsqla_v4 as fsqla

class User(Base, fsqla.FsUserMixin):
  __tablename__ = "users"
  name: Mapped[str] = mapped_column(String(255), nullable=False)
  phone: Mapped[Optional[str]] = mapped_column(String(30), nullable=True)

  stores: Mapped[list["Store"]] = relationship(back_populates="seller") # type: ignore


class Role(Base, fsqla.FsRoleMixin):
  __tablename__ = "roles"


class FsRefreshTracker(Base, fsqla.FsRefreshTrackerMixin):
  __tablename__ = "fs_refresh"
