#
#
# from fastapi import FastAPI
# from typing import Optional
# from pydantic import BaseModel
# from fastapi import Header
#
#
#
# app = FastAPI() #this make app an object of FastAPI class
#
# #now lets create an endpoint
# @app.get("/")
# async def read_root():
#     return {"message": "Hello World"}
#
# #below shows a path parameter
# # @app.get("/greet/{name}")
# # async def greet_name(name: str) -> dict:
# #     return {"message": f"Hello {name}"}
#
# #below shows a query parameter
# #we use special characters like "?" and pass name = value in the URL
# # @app.get("/greet")
# # async def greet_namee(name: str) -> dict:
# #     return {"message": f"Hello {name}"}
#
# #lets combine the both of them
# #here name becomes the path and age becomes the query parameter
# # @app.get("/greet/{name}")
# # async def greet_namee(name: str, age: int) -> dict:
# #     return {"message": f"Hello {name}, You are {age} years old"}
#
# #we can make query parameters optional, we make use of the Optional Class from
# #so we import the optional class
# @app.get("/greet")
# async def greet_namee(name: Optional[str] = "User", age: Optional[int]=0) -> dict:
#     return {"message": f"Hello {name}, You are {age} years old"}
#
# #what if we want to send a request to the server to perform some action in the backend
# #we use the request body
# #to validate the data we create a serialization model,so we import the basemodel class
# #So we begin by creating a class
# class BookCreateModel(BaseModel):#this inherits the basemdodel class
#     title: str
#     author: str
#
# @app.post("/create_book")
# async def create_book(book_data: BookCreateModel):
#     return {
#         "title": book_data.title,
#         "author": book_data.author
#     }
#
# #Headers are metadata sent along a http request or response
# #headers carry authorization,content,User-Agent(e.g browser type) etc
# #To access our headers we would create an api endpoint that is going to simply return all the
# #headers for our specific request, we import the header function
# @app.get("/get_headers",status_code=200)
# async def get_headers(
#         accept:str = Header(None), #if not given return None
#         content_type: str = Header(None),
#         user_agent: str = Header(None),
#         host: str = Header(None)
# ):
#     request_headers = {}
#     request_headers["Accept"] = accept
#     request_headers["Content_Type"] = content_type
#     request_headers["User_Agent"] = user_agent
#     request_headers["Host"] = host
#     return request_headers