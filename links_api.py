from fastapi import HTTPException, APIRouter
from sqlalchemy.orm import Session

from schemas import LinkSchema
from session_db import get_session
from tables_db import Link

router = APIRouter(
    prefix="/links",
    tags=["Links"]
)


@router.get("/")
def get_links():
    db: Session = get_session()
    try:
        return db.query(Link).all()
    finally:
        db.close()


@router.post("/")
def create_link(link: LinkSchema):
    db: Session = get_session()
    try:
        new_link = Link(
            movieId=link.movieId,
            imdbId=link.imdbId,
            tmdbId=link.tmdbId
        )
        db.add(new_link)
        db.commit()
        db.refresh(new_link)
        return new_link
    finally:
        db.close()


@router.get("/{movie_id}")
def get_link(movie_id: str):
    db: Session = get_session()
    try:
        link = db.query(Link).filter(Link.movieId == movie_id).first()

        if not link:
            raise HTTPException(status_code=404, detail="Not found")

        return link
    except HTTPException as err:
        raise HTTPException(status_code=err.status_code, detail=err.detail)
    finally:
        db.close()


@router.put("/{movie_id}")
def update_link(movie_id: str, updated: LinkSchema):
    db: Session = get_session()
    try:
        link = db.query(Link).filter(Link.movieId == movie_id).first()

        if not link:
            raise HTTPException(status_code=404, detail="Not found")

        link.imdbId = updated.imdbId
        link.tmdbId = updated.tmdbId
        db.commit()
        db.refresh(link)
        return link
    except HTTPException as err:
        raise HTTPException(status_code=err.status_code, detail=err.detail)
    finally:
        db.close()


@router.delete("/{movie_id}")
def delete_link(movie_id: str):
    db: Session = get_session()
    try:
        link = db.query(Link).filter(Link.movieId == movie_id).first()

        if not link:
            raise HTTPException(status_code=404, detail="Not found")

        db.delete(link)
        db.commit()

        return link
    except HTTPException as err:
        raise HTTPException(status_code=err.status_code, detail=err.detail)
    finally:
        db.close()
