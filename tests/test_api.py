
import os
import httpx

BASE_URL = os.getenv("API_URL", "http://localhost:8000")


def test_home():
    response = httpx.get(f"{BASE_URL}/")
    assert response.status_code == 200
    assert response.json()["message"] == "Request Management System"


def test_health():
    response = httpx.get(f"{BASE_URL}/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_create_request():
    response = httpx.post(
        f"{BASE_URL}/requests",
        json={
            "username": "Test User",
            "description": "Test request"
        }
    )
    assert response.status_code == 201
    assert response.json()["status"] == "new"


def test_get_requests():
    response = httpx.get(f"{BASE_URL}/requests")
    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_request_lifecycle():
    response = httpx.post(
        f"{BASE_URL}/requests",
        json={
            "username": "Test Student",
            "description": "Computer problem"
        }
    )
    assert response.status_code == 201
    request_id = response.json()["id"]

    response = httpx.get(
        f"{BASE_URL}/requests/{request_id}"
    )
    assert response.status_code == 200

    response = httpx.patch(
        f"{BASE_URL}/requests/{request_id}/status",
        json={"status": "in_progress"}
    )
    assert response.status_code == 200
    assert response.json()["status"] == "in_progress"

    response = httpx.patch(
        f"{BASE_URL}/requests/{request_id}/status",
        json={"status": "completed"}
    )
    assert response.status_code == 200
    assert response.json()["status"] == "completed"

    response = httpx.get(
        f"{BASE_URL}/requests/{request_id}/history"
    )
    assert response.status_code == 200
    history = response.json()

    assert len(history) == 2
    assert history[0]["old_status"] == "new"
    assert history[1]["new_status"] == "completed"


def test_invalid_status():
    response = httpx.patch(
        f"{BASE_URL}/requests/1/status",
        json={"status": "invalid"}
    )
    assert response.status_code == 422


def test_request_not_found():
    response = httpx.get(
        f"{BASE_URL}/requests/2147483647"
    )
    assert response.status_code == 404
