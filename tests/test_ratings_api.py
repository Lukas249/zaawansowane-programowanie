def test_get_ratings_list(client):
    response = client.get("/ratings/")
    data = response.json()

    assert response.status_code == 200
    assert isinstance(data, list)
    assert len(data) == 2
    assert data[0]["rating"] == 4.0


def test_get_rating_by_id_success_and_not_found(client):
    res_ok = client.get("/ratings/1")
    assert res_ok.status_code == 200
    assert res_ok.json()["id"] == 1
    assert res_ok.json()["rating"] == 4.0

    res_404 = client.get("/ratings/123")
    assert res_404.status_code == 404
    assert res_404.json()["detail"] == "Not found"


def test_create_rating(client):
    payload = {"userId": "3", "movieId": "1", "rating": 4.5, "timestamp": 1700000000}
    response = client.post("/ratings/", json=payload)

    assert response.status_code == 200

    created_id = response.json()["id"]

    assert created_id == 3
    assert response.json()["userId"] == "3"
    assert response.json()["movieId"] == "1"
    assert response.json()["rating"] == 4.5
    assert response.json()["timestamp"] == 1700000000

    check = client.get(f"/ratings/{created_id}")
    assert check.status_code == 200
    assert check.json()["userId"] == "3"
    assert check.json()["movieId"] == "1"
    assert check.json()["rating"] == 4.5
    assert check.json()["timestamp"] == 1700000000


def test_update_rating(client):
    payload = {"userId": "1", "movieId": "1", "rating": 1.5, "timestamp": 1700000111}
    response = client.put("/ratings/1", json=payload)

    assert response.status_code == 200
    assert response.json()["rating"] == 1.5

    check = client.get("/ratings/1")
    assert check.json()["rating"] == 1.5


def test_delete_rating(client):
    response = client.delete("/ratings/1")
    assert response.status_code == 200
    assert response.json()["id"] == 1

    check = client.get("/ratings/1")
    assert check.status_code == 404
