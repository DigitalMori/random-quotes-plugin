from sqlalchemy import Column, Integer, String, Text, DateTime
from app.db.base import Base
from app.core.utils import utc_now


class QuoteORM(Base):
    """SQLAlchemy ORM model for quotes managed by random_quotes plugin."""

    __tablename__ = "plugin_random_quotes"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    quote = Column(Text, nullable=False)
    author = Column(String(150), nullable=False)
    category = Column(String(50), nullable=False, default="zen")
    created_at = Column(DateTime, nullable=False, default=utc_now)
