import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient
from app.db import Base,get_db
from app.main import app
from app.seed import seed

@pytest.fixture(scope='session')
def client():
    engine=create_engine('sqlite://',connect_args={'check_same_thread':False},poolclass=StaticPool)
    Base.metadata.create_all(engine)
    session_factory=sessionmaker(bind=engine)
    with session_factory() as s: seed(s)
    def _db():
        with session_factory() as s: yield s
    app.dependency_overrides[get_db]=_db
    with TestClient(app) as test_client: yield test_client
    app.dependency_overrides.clear()
    engine.dispose()
