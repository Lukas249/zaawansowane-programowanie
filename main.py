from fastapi import FastAPI

from tags_api import router as tags_router
from links_api import router as links_router
from ratings_api import router as ratings_router
from movies_api import router as movies_router

app = FastAPI()

app.include_router(movies_router)
app.include_router(links_router)
app.include_router(ratings_router)
app.include_router(tags_router)
