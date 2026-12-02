from pydantic import BaseModel


class MovieSchema(BaseModel):
    movieId: str
    title: str
    genres: str


class LinkSchema(BaseModel):
    movieId: str
    imdbId: str
    tmdbId: str


class RatingSchema(BaseModel):
    userId: str
    movieId: str
    rating: float
    timestamp: int


class TagSchema(BaseModel):
    userId: str
    movieId: str
    tag: str
    timestamp: int
