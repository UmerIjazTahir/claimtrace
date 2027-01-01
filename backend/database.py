from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, declarative_base

# Database file: backend folder mein claimtrace.db
DATABASE_URL = "sqlite:///./claimtrace.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})


# SQLite mein foreign keys khud se on karni parti hain
@event.listens_for(engine, "connect")
def enable_foreign_keys(connection, record):
    connection.execute("PRAGMA foreign_keys=ON")


SessionLocal = sessionmaker(bind=engine, autoflush=False)
Base = declarative_base()


# Har request ko database session deta hai, phir band karta hai
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()