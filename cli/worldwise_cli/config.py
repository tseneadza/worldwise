import os
from pathlib import Path
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from worldwise_core.models.database import Base
from worldwise_core.data.seed import seed_database


def get_database_path() -> Path:
    data_dir = Path.home() / ".worldwise"
    data_dir.mkdir(exist_ok=True)
    return data_dir / "worldwise.db"


def get_engine():
    db_path = get_database_path()
    return create_engine(f"sqlite:///{db_path}")


def init_database():
    engine = get_engine()
    Base.metadata.create_all(engine)
    with Session(engine) as session:
        from worldwise_core.models.database import CountryDB
        count = session.query(CountryDB).count()
        if count == 0:
            seed_database(session)


def get_session() -> Session:
    init_database()
    engine = get_engine()
    return Session(engine)


def get_api_key() -> str:
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        raise ValueError("ANTHROPIC_API_KEY environment variable not set")
    return key
