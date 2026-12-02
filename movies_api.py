from fastapi import HTTPException, APIRouter
from sqlalchemy.orm import Session

from schemas import MovieSchema
from session_db import get_session
from tables_db import Movie

router = APIRouter(
    prefix="/movies",
    tags=["Movies"]
)


@router.get("/")
def get_movies():
    db: Session = get_session()

    try:
        return db.query(Movie).all()
    finally:
        db.close()


@router.post("/")
def create_movie(movie: MovieSchema):
    db: Session = get_session()

    try:
        new_movie = Movie(movieId=movie.movieId, title=movie.title, genres=movie.genres)
        db.add(new_movie)
        db.commit()
        db.refresh(new_movie)
        return new_movie
    finally:
        db.close()


@router.get("/{movie_id}")
def get_movie(movie_id: int):
    db: Session = get_session()

    try:
        movie = db.query(Movie).filter(Movie.movieId == movie_id).first()

        if not movie:
            raise HTTPException(status_code=404, detail="Not found")

        return movie
    except HTTPException as err:
        raise HTTPException(status_code=err.status_code, detail=err.detail)
    finally:
        db.close()


@router.put("/{movie_id}")
def update_movie(movie_id: int, updated: MovieSchema):
    db: Session = get_session()

    try:
        movie = db.query(Movie).filter(Movie.movieId == movie_id).first()

        if not movie:
            raise HTTPException(status_code=404, detail="Not found")

        movie.title = updated.title
        movie.genres = updated.genres
        db.commit()
        db.refresh(movie)
        return movie
    except HTTPException as err:
        raise HTTPException(status_code=err.status_code, detail=err.detail)
    finally:
        db.close()


@router.delete("/{movie_id}")
def delete_movie(movie_id: int):
    db: Session = get_session()

    try:
        movie = db.query(Movie).filter(Movie.movieId == movie_id).first()

        if not movie:
            raise HTTPException(status_code=404, detail="Not found")

        db.delete(movie)
        db.commit()

        return movie
    except HTTPException as err:
        raise HTTPException(status_code=err.status_code, detail=err.detail)
    finally:
        db.close()
