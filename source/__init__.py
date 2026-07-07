

from fastapi import FastAPI, status
from fastapi.responses import JSONResponse
from source.books.routes import book_router
from source.auth.router import auth_router
from contextlib import asynccontextmanager #For our lifespan event
from source.database.main import init_db
from source.reviews.routes import review_router
from .errors import register_all_errors
from .middleware import register_middleware


@asynccontextmanager
async def life_span(app: FastAPI):
    print(f"server is starting....")
    await init_db()
    yield
    print(f"server has been stopped")



version = "v1"

app = FastAPI(
    title="Bookly",
    description="A REST API for a book review web service",
    version=version,
    contact={
        "email": "chizi.alete@yahoo.com"
    }
    #lifespan=life_span
)



register_all_errors(app)

#registering our errors comes before registering our middleware
register_middleware(app)



app.include_router(book_router, prefix=f"/api/{version}/books",
                   tags=["books"])

app.include_router(auth_router, prefix=f"/api/{version}/auth",
                   tags=["auth"])


app.include_router(review_router, prefix=f"/api/{version}/reviews",
                   tags=["reviews"])

#pip freeze > requirements.txt
#this helps keep a record of our versions in our requirement file
