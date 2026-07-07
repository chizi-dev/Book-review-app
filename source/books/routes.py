
from fastapi import APIRouter,status, Depends
from fastapi.exceptions import HTTPException
from source.books.books_list import books
from source.books.schemas import Book,BookUpdateModel, BookCreateModel,BookResponseModel, BookDetailModel
from sqlmodel.ext.asyncio.session import AsyncSession
from source.books.service import BookService
from typing import List
from source.database.main import get_session
from source.auth.dependencies import AccessTokenBearer,RoleChecker
from source.errors import BookNotFound



#Create a router object from APIRouter class
book_router = APIRouter()
book_service = BookService()
access_token_bearer = AccessTokenBearer()
role_checker = Depends(RoleChecker(["admin", "user"]))

@book_router.get("/",response_model=List[Book],
                 dependencies=[role_checker]) #response_model describes the shape of what we are returning
#List[Book] says expect a list and validate each item against the Book schema
async def get_all_books(session: AsyncSession = Depends(get_session),
                        token_details: dict =Depends(access_token_bearer)):
    #We can specify how we want our data to return the data books,

    books = await book_service.get_all_books(session)
    return books


#we can get all books by a user
@book_router.get("/user/{user_uid}",response_model=List[Book],
                 dependencies=[role_checker])
async def get_all_user_books(user_uid:str,
                             session: AsyncSession = Depends(get_session),
                        token_details: dict =Depends(access_token_bearer)):

    books = await book_service.get_user_books(user_uid,session)
    return books



@book_router.post("/",status_code=status.HTTP_201_CREATED,
                  response_model=BookResponseModel)
async def create_books(book_data: BookCreateModel,
                       session: AsyncSession = Depends(get_session),
                       token_details: dict =Depends(access_token_bearer)) -> dict:
    # new_book = book_data.model_dump()
    # #Pydantic allows us use model_dump as a dictionary, it converts the data to a dictionary so we can append to list
    # books.append(new_book)

    user_id = token_details.get("user")["user_uid"]
    new_book = await book_service.create_book(book_data,user_id,session)

    return new_book

@book_router.get("/{book_uid}",response_model=BookDetailModel,
                 dependencies=[role_checker])
async def get_book(book_uid: str,session: AsyncSession = Depends(get_session),
                   token_details: dict =Depends(access_token_bearer)) -> dict:
    # for book in books:
    #     if book["id"] == book_id:
    #         return book
    book = await book_service.get_book(book_uid,session)
    if book:
        return book
    else:
        raise BookNotFound()

@book_router.patch("/{book_uid}",response_model=BookResponseModel,
                   dependencies=[role_checker])
async def update_book(book_uid: str,book_update: BookUpdateModel,
                      session: AsyncSession = Depends(get_session),
                      token_details: dict =Depends(access_token_bearer)) -> dict:
    # for book in books:
    #     if book["id"] == book_id:
    #         book["title"] = book_update.title
    #         book["author"] = book_update.author
    #         book["publisher"] = book_update.publisher
    #         book["page_count"] = book_update.page_count
    #         book["language"] = book_update.language
    #         return book
    print(user_credentials)
    updated_book = await book_service.update_book(book_uid,book_update,session)
    if updated_book is None:
        raise BookNotFound()
    else:
        return updated_book

@book_router.delete("/{book_uid}",status_code=status.HTTP_204_NO_CONTENT,
                    dependencies=[role_checker])
async def delete_book(book_uid: str,session: AsyncSession = Depends(get_session),
                      token_details: dict =Depends(access_token_bearer)):
    # for book in books:
    #     if book["id"] == book_id:
    #         books.remove(book)
    #
    #         return {}
    print(user_credentials)
    book_to_delete = await book_service.delete_book(book_uid,session)
    if book_to_delete is None:
        raise BookNotFound()
    else:
        return {}

