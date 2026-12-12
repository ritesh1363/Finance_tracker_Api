from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker,DeclarativeBase



DATABASE_URL = "postgresql://postgres:8520@localhost:5432/finance_db"

Engine=create_engine(DATABASE_URL)
Sessionlocal = sessionmaker(
    bind=Engine,
    autocommit=False,
    autoflush=False
)


def get_db():
    db=Sessionlocal()
    try:
        yield db
    finally:
        db.close()

class Base(DeclarativeBase):
    pass