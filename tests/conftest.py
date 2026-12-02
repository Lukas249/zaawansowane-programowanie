import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from main import app
from tables_db import Base, Movie, Link, Rating, Tag
import movies_api as movies_router
import links_api as links_router
import ratings_api as ratings_router
import tags_api as tags_router


@pytest.fixture
def db_session(monkeypatch):
    engine = create_engine(
        "sqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    def override_get_session():
        return TestingSessionLocal()

    monkeypatch.setattr(movies_router, "get_session", override_get_session)
    monkeypatch.setattr(links_router, "get_session", override_get_session)
    monkeypatch.setattr(ratings_router, "get_session", override_get_session)
    monkeypatch.setattr(tags_router, "get_session", override_get_session)

    db = TestingSessionLocal()
    db.add_all([
        Movie(movieId="1", title="Toy Story (1995)", genres="Adventure|Animation|Children|Comedy|Fantasy"),
        Movie(movieId="2", title="Jumanji (1995)", genres="Adventure|Children|Fantasy"),
        Link(movieId="1", imdbId="0114709", tmdbId="862"),
        Link(movieId="2", imdbId="0113497", tmdbId="8844"),
        Rating(userId="1", movieId="1", rating=4.0, timestamp=964982703),
        Rating(userId="2", movieId="2", rating=5.0, timestamp=964982800),
        Tag(userId="1", movieId="1", tag="pixar", timestamp=1445714994),
        Tag(userId="2", movieId="2", tag="board game", timestamp=1445715000),
    ])
    db.commit()
    yield db
    db.close()


@pytest.fixture
def client(db_session):
    return TestClient(app)
