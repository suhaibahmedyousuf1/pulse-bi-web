from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.sql import func
from app.db.session import Base

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    is_admin = Column(Boolean, default=False)

class SchemaRegistry(Base):
    __tablename__ = "schema_registry"
    id = Column(Integer, primary_key=True, index=True)
    table_name = Column(String, nullable=False, index=True)
    column_name = Column(String, nullable=False)
    data_type = Column(String, nullable=False) # e.g., integer, varchar, date
    semantic_role = Column(String, nullable=True) # metric, dimension, id
    friendly_label = Column(String, nullable=True)
    description = Column(Text, nullable=True)

class DashboardConfig(Base):
    __tablename__ = "dashboard_configs"
    id = Column(Integer, primary_key=True, index=True)
    scenario_name = Column(String, unique=True, nullable=False, index=True) # e.g., "sales", "lms"
    config_data = Column(JSONB, nullable=False, default={}) # Stores layout, charts, etc.

class QueryLog(Base):
    __tablename__ = "query_logs"
    id = Column(Integer, primary_key=True, index=True)
    question = Column(Text, nullable=False)
    generated_sql = Column(Text, nullable=True)
    scenario_name = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())