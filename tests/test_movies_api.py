def test_get_movies_list(client):
    response = client.get("/movies/")
    data = response.json()

    assert response.status_code == 200
    assert isinstance(data, list)
    assert len(data) == 2
    assert data[0]["movieId"] == "1"
    assert data[0]["title"] == "Toy Story (1995)"
    assert data[0]["genres"] == "Adventure|Animation|Children|Comedy|Fantasy"


def test_get_movie_by_id_success(client):
    res_ok = client.get("/movies/2")
    data = res_ok.json()

    assert res_ok.status_code == 200
    assert data["movieId"] == "2"
    assert data["title"] == "Jumanji (1995)"
    assert data["genres"] == "Adventure|Children|Fantasy"


def test_get_movie_by_id_not_found(client):
    res_not_found = client.get("/movies/3")
    data = res_not_found.json()

    assert res_not_found.status_code == 404
    assert data["detail"] == "Not found"


def test_create_movie(client):
    payload = {"movieId": "3", "title": "Grumpier Old Men (1995)", "genres": "Comedy|Romance"}
    response = client.post("/movies/", json=payload)

    assert response.status_code == 200
    assert response.json()["movieId"] == "3"
    assert response.json()["title"] == "Grumpier Old Men (1995)"
    assert response.json()["genres"] == "Comedy|Romance"

    check = client.get("/movies/3")

    assert check.status_code == 200
    assert check.json()["movieId"] == "3"
    assert check.json()["title"] == "Grumpier Old Men (1995)"
    assert check.json()["genres"] == "Comedy|Romance"


def test_update_movie(client):
    payload = {"movieId": "1", "title": "Toy Story", "genres": "Animation"}
    response = client.put("/movies/1", json=payload)

    assert response.status_code == 200
    assert response.json()["title"] == "Toy Story"
    assert response.json()["genres"] == "Animation"

    check = client.get("/movies/1")
    assert check.json()["title"] == "Toy Story"
    assert check.json()["genres"] == "Animation"


def test_delete_movie(client):
    response = client.delete("/movies/1")

    assert response.status_code == 200
    assert response.json()["movieId"] == "1"

    check = client.get("/movies/1")
    assert check.status_code == 404
