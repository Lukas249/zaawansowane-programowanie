def test_get_tags_list(client):
    response = client.get("/tags/")
    data = response.json()

    assert response.status_code == 200
    assert isinstance(data, list)
    assert len(data) == 2
    assert data[0]["tag"] == "pixar"


def test_get_tag_by_id_success_and_not_found(client):
    res_ok = client.get("/tags/1")
    assert res_ok.status_code == 200
    assert res_ok.json()["id"] == 1
    assert res_ok.json()["tag"] == "pixar"

    res_404 = client.get("/tags/643")
    assert res_404.status_code == 404
    assert res_404.json()["detail"] == "Not found"


def test_create_tag(client):
    payload = {"userId": "3", "movieId": "1", "tag": "masterpiece", "timestamp": 1700000222}
    response = client.post("/tags/", json=payload)

    assert response.status_code == 200
    created_id = response.json()["id"]
    assert created_id == 3
    assert response.json()["userId"] == "3"
    assert response.json()["movieId"] == "1"
    assert response.json()["tag"] == "masterpiece"
    assert response.json()["timestamp"] == 1700000222

    check = client.get(f"/tags/{created_id}")
    assert check.status_code == 200
    assert check.json()["userId"] == "3"
    assert check.json()["movieId"] == "1"
    assert check.json()["tag"] == "masterpiece"
    assert check.json()["timestamp"] == 1700000222


def test_update_tag(client):
    payload = {"userId": "1", "movieId": "1", "tag": "updated_tag", "timestamp": 1700000333}
    response = client.put("/tags/1", json=payload)

    assert response.status_code == 200
    assert response.json()["tag"] == "updated_tag"

    check = client.get("/tags/1")
    assert check.json()["tag"] == "updated_tag"


def test_delete_tag(client):
    response = client.delete("/tags/1")
    assert response.status_code == 200
    assert response.json()["id"] == 1

    check = client.get("/tags/1")
    assert check.status_code == 404
