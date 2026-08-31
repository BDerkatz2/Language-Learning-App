"""
Additional gamification models
"""
from sqlalchemy import Column, Integer, String, DateTime, Date, ForeignKey, JSON
from sqlalchemy.sql import func
from app.core.database import Base
import uuid


def generate_uuid():
    return str(uuid.uuid4())


class GamificationStats(Base):
    __tablename__ = "gamification_stats"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, unique=True, index=True)
    
    level = Column(Integer, default=1, nullable=False)
    total_xp = Column(Integer, default=0, nullable=False, index=True)
    current_streak = Column(Integer, default=0, nullable=False)
    longest_streak = Column(Integer, default=0, nullable=False)
    last_login_date = Column(Date)
    
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class XpTransaction(Base):
    __tablename__ = "xp_transactions"
    
    id = Column(String, primary_key=True, default=generate_uuid)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    activity = Column(String, nullable=False)
    xp_amount = Column(Integer, nullable=False)
    activity_metadata = Column(JSON)  # Renamed from 'metadata' to avoid SQLAlchemy conflict
    
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
