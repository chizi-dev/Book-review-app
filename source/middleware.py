

from fastapi import FastAPI, status
from fastapi.requests import Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
import time
import logging


logger = logging.getLogger("uvicorn.access")
#to disable
logger.disabled = True #read more on logging, ut used to hide all logs

def register_middleware(app: FastAPI):

    @app.middleware("http")
    async def custom_logging(request: Request, call_next):

        start_time = time.time()


        response = await call_next(request)

        processing_time = time.time() - start_time

        message = (f"{request.client.host}:{request.client.port} "
                   f"{request.method} - {request.url.path} - {response.status_code} "
                   f"completed after {processing_time}")

        print(message)
        return response


    app.add_middleware(
        CORSMiddleware,
        allow_origins = ["*"],
        allow_methods = ["*"],
        allow_headers = ["*"],
        allow_credentials = True
    )

    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts = ["localhost", "127.0.0.1",
                         "https://book-review-app-4-t8f1.onrender.com/"]
    )



    #If we dont want to use dependency injection for our authorization we can als0
    #set up a middleware function
    # @app.middleware("http")
    # async def authorization(request: Request, call_next):
    #     if not "Authorization" in request.headers:
    #         #we cannot raise exceptions and return them as responses
    #         #in our middleware, we can raise exceptions but not return them as responses
    #         return JSONResponse(
    #             content={
    #                 "message": "Not Authenticated",
    #                 "resolution": "Please provide the right credentials to proceed"
    #             },
    #             status_code=status.HTTP_401_UNAUTHORIZED
    #         )
    #     response = await call_next(request)
    #
    #     return response