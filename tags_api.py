from fastapi import HTTPException, APIRouter
from sqlalchemy.orm import Session

from schemas import TagSchema
from session_db import get_session
from tables_db import Tag

router = APIRouter(
    prefix="/tags",
    tags=["Tags"]
)


@router.get("/")
def get_tags():
    db: Session = get_session()
    try:
        return db.query(Tag).all()
    finally:
        db.close()


@router.post("/")
def create_tag(tag: TagSchema):
    db: Session = get_session()
    try:
        new_tag = Tag(
            userId=tag.userId,
            movieId=tag.movieId,
            tag=tag.tag,
            timestamp=tag.timestamp
        )
        db.add(new_tag)
        db.commit()
        db.refresh(new_tag)
        return new_tag
    finally:
        db.close()


@router.get("/{tag_id}")
def get_tag(tag_id: int):
    db: Session = get_session()
    try:
        tag = db.query(Tag).filter(Tag.id == tag_id).first()

        if not tag:
            raise HTTPException(status_code=404, detail="Not found")

        return tag
    except HTTPException as err:
        raise HTTPException(status_code=err.status_code, detail=err.detail)
    finally:
        db.close()


@router.put("/{tag_id}")
def update_tag(tag_id: int, updated: TagSchema):
    db: Session = get_session()
    try:
        tag = db.query(Tag).filter(Tag.id == tag_id).first()

        if not tag:
            raise HTTPException(status_code=404, detail="Not found")

        tag.userId = updated.userId
        tag.movieId = updated.movieId
        tag.tag = updated.tag
        tag.timestamp = updated.timestamp
        db.commit()
        db.refresh(tag)
        return tag
    except HTTPException as err:
        raise HTTPException(status_code=err.status_code, detail=err.detail)
    finally:
        db.close()


@router.delete("/{tag_id}")
def delete_tag(tag_id: int):
    db: Session = get_session()
    try:
        tag = db.query(Tag).filter(Tag.id == tag_id).first()

        if not tag:
            raise HTTPException(status_code=404, detail="Not found")

        db.delete(tag)
        db.commit()

        return tag
    except HTTPException as err:
        raise HTTPException(status_code=err.status_code, detail=err.detail)
    finally:
        db.close()
