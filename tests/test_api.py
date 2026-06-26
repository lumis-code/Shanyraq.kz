import uuid

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_auth_listing_and_comments_flow():
    username = f"user_{uuid.uuid4().hex[:8]}@example.com"
    password = "secret123"

    register_response = client.post(
        "/auth/users/",
        json={
            "username": username,
            "phone": "+77001234567",
            "password": password,
            "name": "Test User",
            "city": "Almaty",
        },
    )
    assert register_response.status_code == 200
    assert register_response.json()["username"] == username

    login_response = client.post(
        "/auth/users/login",
        data={"username": username, "password": password},
    )
    assert login_response.status_code == 200
    token = login_response.json()["access_token"]
    assert token

    me_response = client.get(
        "/auth/users/me",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert me_response.status_code == 200
    assert me_response.json()["username"] == username

    create_listing_response = client.post(
        "/shanyraks/",
        json={
            "type": "apartment",
            "price": 150000.0,
            "address": "Abay 10",
            "area": 65.5,
            "rooms_count": 2,
            "description": "Bright apartment",
        },
        headers={"Authorization": f"Bearer {token}"},
    )
    assert create_listing_response.status_code == 200
    listing_id = create_listing_response.json()["id"]

    listing_response = client.get(f"/shanyraks/{listing_id}")
    assert listing_response.status_code == 200
    assert listing_response.json()["total_comments"] == 0

    comment_response = client.post(
        f"/shanyraks/{listing_id}/comments",
        json={"content": "Great place"},
        headers={"Authorization": f"Bearer {token}"},
    )
    assert comment_response.status_code == 200

    comments_response = client.get(f"/shanyraks/{listing_id}/comments")
    assert comments_response.status_code == 200
    assert comments_response.json()["comments"][0]["content"] == "Great place"
