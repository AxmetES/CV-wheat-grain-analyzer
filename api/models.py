from sqlalchemy import String, Float
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func
from datetime import datetime
from typing import Optional

from api.database import Base


class Analysis(Base):
    __tablename__ = "analyses"

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[Optional[str]] = mapped_column(String)
    username: Mapped[Optional[str]] = mapped_column(String)
    total: Mapped[int] = mapped_column()
    healthy: Mapped[int] = mapped_column()
    bad: Mapped[int] = mapped_column()
    impurity: Mapped[int] = mapped_column()
    bad_percent: Mapped[float] = mapped_column(Float)
    verdict: Mapped[str] = mapped_column(String)

    created_at: Mapped[datetime] = mapped_column(default=func.now())