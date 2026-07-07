
#We want to handle all errors
from typing import Callable, Any
from fastapi.requests import Request
from fastapi.responses import JSONResponse
from fastapi import FastAPI, status

class BooklyException(Exception):
    """This is the base class for all bookly errors"""
    pass

class InvalidToken(BooklyException):
    """User has provided an invalid token"""
    pass

class RevokedToken(BooklyException):
    """User has provided a token that has been revoked"""
    pass

class AccessTokenRequired(BooklyException):
    """User has provided a refresh token when an access token is needed"""
    pass

class RefreshTokenRequired(BooklyException):
    """User has provided an access token when a refresh token is needed"""
    pass

class UserAlreadyExists(BooklyException):
    """User has provided an email for a user who exists during signup"""
    pass

class InsufficientPermission(BooklyException):
    """User does not have the necessary permissions to perform this action"""
    pass

class BookNotFound(BooklyException):
    """Book not found"""
    pass

class UserNotFound(BooklyException):
    """User not found"""
    pass

class InvalidDetails(BooklyException):
    """Invalid email or password"""
    pass

class AccountNotVerified(Exception):
    """Account not verified"""
    pass



#this function would return a status code we expect with the response once an
#exception is being raised
def create_exception_handler(status_code: int,initial_details: Any
                             )-> Callable[[Request,Exception], JSONResponse]:

    async def exception_handler(request: Request,exc: BooklyException):

        return JSONResponse(
            content=initial_details,
            status_code=status_code
        )

    return exception_handler

def register_all_errors(app: FastAPI):
    app.add_exception_handler(UserAlreadyExists,
                              create_exception_handler(
                                  status_code=status.HTTP_403_FORBIDDEN,
                                  initial_details={
                                      "message": "User with email already exists",
                                      "error_code": "user_exists"
                                  }))

    app.add_exception_handler(AccessTokenRequired,
                              create_exception_handler(
                                  status_code=status.HTTP_401_UNAUTHORIZED,
                                  initial_details={
                                      "message": "Please provide a valid token Access",
                                      "resolution": "Please get an access token",
                                      "error_code": "access_token_required"
                                  }))

    app.add_exception_handler(RefreshTokenRequired,
                              create_exception_handler(
                                  status_code=status.HTTP_403_FORBIDDEN,
                                  initial_details={
                                      "message": "Please provide a valid refresh token",
                                      "resolution": "Please get a refresh token",
                                      "error_code": "refresh_token_required"
                                  }))

    app.add_exception_handler(InvalidToken,
                              create_exception_handler(
                                  status_code=status.HTTP_401_UNAUTHORIZED,
                                  initial_details={
                                      "message": "Token is invalid or expired",
                                      "error_code": "Token_invalid"
                                  }))

    app.add_exception_handler(InvalidDetails,
                              create_exception_handler(
                                  status_code=status.HTTP_403_FORBIDDEN,
                                  initial_details={
                                      "message": "Invalid email or password",
                                      "error_code": "invalid_credentials"
                                  }))

    app.add_exception_handler(InsufficientPermission,
                              create_exception_handler(
                                  status_code=status.HTTP_403_FORBIDDEN,
                                  initial_details={
                                      "message": "No Permission given",
                                      "error_code": "Not_allowed"
                                  }))

    app.add_exception_handler(UserNotFound,
                              create_exception_handler(
                                  status_code=status.HTTP_404_NOT_FOUND,
                                  initial_details={
                                      "message": "User not found",
                                      "error_code": "user_not_found"
                                  }))

    app.add_exception_handler(UserAlreadyExists,
                              create_exception_handler(
                                  status_code=status.HTTP_403_FORBIDDEN,
                                  initial_details={
                                      "message": "User with email already exists",
                                      "error_code": "user_exists"
                                  }))

    app.add_exception_handler(AccountNotVerified,
                              create_exception_handler(
                                  status_code=status.HTTP_403_FORBIDDEN,
                                  initial_details={"message": "Account not Verified",
                                                   "error_code": "account_not_verified",
                                                   "resolution": "Please check your mail"}))



    # this would handle our code errors. we can also log the errors too
    @app.exception_handler(500)
    async def internal_server_error(request, exception):
        return JSONResponse(
            content={"message": "Oops! Something went wrong",
                     "error_code": "server_error"},
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR
        )