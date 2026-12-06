import shutil
from datetime import datetime, timedelta, timezone

import pytest
import jwt
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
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
def agent_test_signer():
    private_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
    private_pem = private_key.private_bytes(
        serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8, serialization.NoEncryption(),
    ).decode()
    public_pem = private_key.public_key().public_bytes(
        serialization.Encoding.PEM, serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode()
    return private_pem, public_pem


@pytest.fixture
def agent_auth(monkeypatch, agent_test_signer):
    private_pem, public_pem = agent_test_signer
    issuer, audience = "https://identity.atlas.test", "agentos-test"
    monkeypatch.setenv("PLATFORM_ENVIRONMENT", "test")
    monkeypatch.setenv("PLATFORM_AUTH_ISSUER", issuer)
    monkeypatch.setenv("PLATFORM_AUTH_AUDIENCE", audience)
    monkeypatch.delenv("PLATFORM_AUTH_PUBLIC_KEYS_JSON", raising=False)
    monkeypatch.setenv("PLATFORM_AUTH_PUBLIC_KEY_PEM", public_pem)
    monkeypatch.delenv("PLATFORM_AUTH_JWKS_URL", raising=False)

    def issue(*, subject="user:test-operator", tenant="tenant:test", roles=None, scopes=None, **overrides):
        claims = {
            "iss": issuer, "aud": audience, "sub": subject, "tenant_id": tenant,
            "roles": roles or ["operator", "reviewer", "agent_service", "atlas_curator"],
            "scopes": scopes or [
                "agent:run", "agent:read", "agent:approve", "decision:run",
                "decision:read", "decision:review", "decision:observe",
                "watchlist:read", "watchlist:observe",
                "watchlist:review",
                "atlas:meaning-review:record", "atlas:meaning-review:read",
                "atlas:meaning-review:propose", "atlas:feedback:propose", "atlas:feedback:read",
                "atlas:feedback:review:read", "atlas:feedback:review:record",
            ],
            "iat": datetime.now(timezone.utc), "exp": datetime.now(timezone.utc) + timedelta(minutes=5),
        }
        claims.update(overrides)
        return jwt.encode(claims, private_pem, algorithm="RS256")

    return issue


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
def client(tmp_path, monkeypatch, seeded_db, agent_auth):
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
    with TestClient(main.app, headers={"Authorization": f"Bearer {agent_auth()}"}) as c:
        c.sessions = maker
        yield c
    main.app.dependency_overrides.clear()
    engine.dispose()
