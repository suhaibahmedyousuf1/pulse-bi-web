from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from app.core.config import settings

#admin/app engine (For reading/writing platform metadata)
engine = create_engine(settings.DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

#read-only engine (for the LLM pipeline to execute queries safely)
readonly_engine = create_engine(settings.READONLY_DATABASE_URL)

#base class for SQLalchemy models
Base = declarative_base()

#dependency for FastAPI endpoints
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()