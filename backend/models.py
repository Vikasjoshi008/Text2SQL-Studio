from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func
from backend.database import Base


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    full_name = Column(String, nullable=True)
    hashed_password = Column(String, nullable=True)  # nullable for Google users
    google_id = Column(String, unique=True, nullable=True, index=True)
    auth_provider = Column(String, default="local")  # "local" or "google"
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class QueryHistory(Base):
    __tablename__ = "query_history"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    database_context = Column(Text, nullable=False)
    question = Column(Text, nullable=False)
    sql_query = Column(Text, nullable=False)
    explanation = Column(Text, nullable=False)
    tables_used = Column(Text, nullable=False)          # JSON string
    conditions_applied = Column(Text, nullable=False)   # JSON string
    ticket_json = Column(Text, nullable=False)          # JSON string
    created_at = Column(DateTime(timezone=True), server_default=func.now())