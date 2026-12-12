import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from main import app
from app.database import Base, get_db

SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(
    SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False}
)
TestingSessionLocal = sessionmaker(bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
client = TestClient(app)


@pytest.fixture(scope="module", autouse=True)
def setup_and_teardown():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


def get_token(email="user@example.com", password="password123"):
    client.post("/auth/register", json={
        "email": email,
        "password": password
    })
    res = client.post("/auth/login", json={
        "email": email,
        "password": password
    })
    return res.json()["access_token"]


def test_borrow_limit():
    token = get_token()
    headers = {"Authorization": f"Bearer {token}"}

    client.post(
        "/readers/",
        json={"name": "Reader 1", "email": "reader1@mail.com"},
        headers=headers,
    )

    for i in range(1, 5):
        client.post(
            "/books/",
            json={"title": f"Book {i}", "author": "Author", "copies": 1},
            headers=headers,
        )

    for i in range(1, 4):
        res = client.post(
            "/borrow/", json={"book_id": i, "reader_id": 1}, headers=headers
        )
        assert res.status_code == 200

    res = client.post("/borrow/", json={
        "book_id": 4, "reader_id": 1
    }, headers=headers)
    assert res.status_code == 400
    assert "already has 3 books" in res.text


def test_borrow_unavailable_book():
    token = get_token("user2@mail.com", "pass2")
    headers = {"Authorization": f"Bearer {token}"}

    client.post(
        "/readers/",
        json={"name": "Reader 2", "email": "reader2@mail.com"},
        headers=headers,
    )
    client.post(
        "/books/",
        json={"title": "Zero Copy", "author": "NoOne", "copies": 0},
        headers=headers,
    )

    res = client.post("/borrow/", json={
        "book_id": 5, "reader_id": 2
    }, headers=headers)
    assert res.status_code == 400
    assert "unavailable" in res.text.lower()


def test_protected_without_token():
    res = client.get("/readers/")
    assert res.status_code == 401


def test_protected_with_token():
    token = get_token("secure@mail.com", "securepass")
    headers = {"Authorization": f"Bearer {token}"}
    res = client.get("/readers/", headers=headers)
    assert res.status_code == 200


def create_reader_and_book(headers, email, copies=1):
    reader = client.post(
        "/readers/",
        json={"name": "Reader", "email": email},
        headers=headers,
    ).json()
    book = client.post(
        "/books/",
        json={"title": "Returnable", "author": "Author", "copies": copies},
        headers=headers,
    ).json()
    return {"book_id": book["id"], "reader_id": reader["id"]}


def test_return_book_restores_copy():
    headers = {"Authorization": f"Bearer {get_token('ret1@mail.com')}"}
    loan = create_reader_and_book(headers, "reader-ret1@mail.com")

    assert client.post("/borrow/", json=loan, headers=headers).is_success
    assert client.get(f"/books/{loan['book_id']}").json()["copies"] == 0

    res = client.post("/return/", json=loan, headers=headers)
    assert res.status_code == 200
    assert client.get(f"/books/{loan['book_id']}").json()["copies"] == 1


def test_return_book_twice():
    headers = {"Authorization": f"Bearer {get_token('ret2@mail.com')}"}
    loan = create_reader_and_book(headers, "reader-ret2@mail.com")

    client.post("/borrow/", json=loan, headers=headers)
    assert client.post("/return/", json=loan, headers=headers).is_success

    res = client.post("/return/", json=loan, headers=headers)
    assert res.status_code == 404
    assert client.get(f"/books/{loan['book_id']}").json()["copies"] == 1


def test_return_not_borrowed_book():
    headers = {"Authorization": f"Bearer {get_token('ret3@mail.com')}"}
    loan = create_reader_and_book(headers, "reader-ret3@mail.com")

    res = client.post("/return/", json=loan, headers=headers)
    assert res.status_code == 404


def test_return_without_token():
    res = client.post("/return/", json={"book_id": 1, "reader_id": 1})
    assert res.status_code == 401
