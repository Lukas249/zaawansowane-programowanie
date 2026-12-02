def test_get_links_list(client):
    response = client.get("/links/")
    data = response.json()

    assert response.status_code == 200
    assert isinstance(data, list)
    assert len(data) == 2
    assert data[0]["imdbId"] == "0114709"


def test_get_link_by_id_success_and_not_found(client):
    res_ok = client.get("/links/1")
    assert res_ok.status_code == 200
    assert res_ok.json()["movieId"] == "1"
    assert res_ok.json()["tmdbId"] == "862"

    res_404 = client.get("/links/5543")
    assert res_404.status_code == 404
    assert res_404.json()["detail"] == "Not found"


def test_create_link(client):
    payload = {"movieId": "3", "imdbId": "0113228", "tmdbId": "15602"}
    response = client.post("/links/", json=payload)

    assert response.status_code == 200
    assert response.json()["movieId"] == "3"
    assert response.json()["imdbId"] == "0113228"
    assert response.json()["tmdbId"] == "15602"

    check = client.get("/links/3")
    assert check.status_code == 200
    assert check.json()["movieId"] == "3"
    assert check.json()["imdbId"] == "0113228"
    assert check.json()["tmdbId"] == "15602"


def test_update_link(client):
    payload = {"movieId": "1", "imdbId": "812", "tmdbId": "111"}
    response = client.put("/links/1", json=payload)

    assert response.status_code == 200
    assert response.json()["imdbId"] == "812"

    check = client.get("/links/1")
    assert check.json()["tmdbId"] == "111"


def test_delete_link(client):
    response = client.delete("/links/1")
    assert response.status_code == 200
    assert response.json()["movieId"] == "1"

    check = client.get("/links/1")
    assert check.status_code == 404
