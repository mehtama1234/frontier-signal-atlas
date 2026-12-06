import shutil

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app import main
from app.db.seed_from_repos import seed_all
from app.db.migrations import upgrade_database
from app.db.session import ROOT, session
from app.routers import agents
from app.services import agent_dag
from app.services.reviewer_auth import authenticated_reviewer
from app.config import settings


@pytest.fixture(scope="session")
def seeded_db(tmp_path_factory):
    path = tmp_path_factory.mktemp("catalog") / "seed.db"
    engine = create_engine("sqlite:///" + str(path))
    upgrade_database(engine)
    with sessionmaker(engine)() as db:
        seed_all(db, ROOT)
    engine.dispose()
    return path


@pytest.fixture
def client(tmp_path, monkeypatch, seeded_db):
    shutil.copyfile(seeded_db, tmp_path / "test.db")
    engine = create_engine(
        "sqlite:///" + str(tmp_path / "test.db"),
        connect_args={"check_same_thread": False},
    )
    maker = sessionmaker(engine, expire_on_commit=False)

    def local():
        with maker() as db:
            yield db

    main.app.dependency_overrides[session] = local
    main.app.dependency_overrides[authenticated_reviewer] = lambda: "ci-reviewer"
    monkeypatch.setattr(settings, "allow_unauthenticated_reviewer_actions", True)
    monkeypatch.setattr(main, "engine", engine)
    monkeypatch.setattr(main, "Session", maker)
    monkeypatch.setattr(agents, "Session", maker)
    monkeypatch.setattr(agent_dag, "Session", maker)
    with TestClient(main.app) as c:
        c.sessions = maker
        yield c
    main.app.dependency_overrides.clear()
    engine.dispose()
