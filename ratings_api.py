from fastapi import HTTPException, APIRouter
from sqlalchemy.orm import Session

from schemas import RatingSchema
from session_db import get_session
from tables_db import Rating

router = APIRouter(
    prefix="/ratings",
    tags=["Ratings"]
)


@router.get("/")
def get_ratings():
    db: Session = get_session()
    try:
        return db.query(Rating).all()
    finally:
        db.close()


@router.post("/")
def create_rating(rating: RatingSchema):
    db: Session = get_session()
    try:
        new_rating = Rating(
            userId=rating.userId,
            movieId=rating.movieId,
            rating=rating.rating,
            timestamp=rating.timestamp
        )
        db.add(new_rating)
        db.commit()
        db.refresh(new_rating)
        return new_rating
    finally:
        db.close()


@router.get("/{rating_id}")
def get_rating(rating_id: int):
    db: Session = get_session()
    try:
        rating = db.query(Rating).filter(Rating.id == rating_id).first()

        if not rating:
            raise HTTPException(status_code=404, detail="Not found")

        return rating
    except HTTPException as err:
        raise HTTPException(status_code=err.status_code, detail=err.detail)
    finally:
        db.close()


@router.put("/{rating_id}")
def update_rating(rating_id: int, updated: RatingSchema):
    db: Session = get_session()
    try:
        rating = db.query(Rating).filter(Rating.id == rating_id).first()

        if not rating:
            raise HTTPException(status_code=404, detail="Not found")

        rating.userId = updated.userId
        rating.movieId = updated.movieId
        rating.rating = updated.rating
        rating.timestamp = updated.timestamp
        db.commit()
        db.refresh(rating)
        return rating
    except HTTPException as err:
        raise HTTPException(status_code=err.status_code, detail=err.detail)
    finally:
        db.close()


@router.delete("/{rating_id}")
def delete_rating(rating_id: int):
    db: Session = get_session()
    try:
        rating = db.query(Rating).filter(Rating.id == rating_id).first()

        if not rating:
            raise HTTPException(status_code=404, detail="Not found")

        db.delete(rating)
        db.commit()

        return rating
    except HTTPException as err:
        raise HTTPException(status_code=err.status_code, detail=err.detail)
    finally:
        db.close()
