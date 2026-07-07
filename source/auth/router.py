
#this would handle our authentication

from fastapi import APIRouter, Depends, status, BackgroundTasks
from .schemas import (UserCreateModel, UserResponseModel, UserLoginModel,
                      UserBooksModel, EmailModel, SignUpModel,
                      PasswordResetModel,PasswordResetConfirmModel)

from .service import UserService
from sqlmodel.ext.asyncio.session import AsyncSession
from source.database.main import get_session
from fastapi.exceptions import HTTPException
from .utils import (create_access_token, decode_token, verify_password,
                    create_url_safe_token,decode_url_safe_token,generate_passwd_hash)
from fastapi.responses import JSONResponse
from datetime import timedelta
from .dependencies import RefreshTokenBearer, AccessTokenBearer, get_current_user,RoleChecker
from source.database.redis import add_jti_to_blocklist
from datetime import datetime
from source.errors import (
UserAlreadyExists,InvalidDetails,InvalidToken
)

from source.config import Config
from source.database.main import get_session
from source.celery_tasks import send_email

auth_router = APIRouter()
user_service = UserService()
role_checker = RoleChecker(["admin", "user"])

REFRESH_TOKEN_EXPIRY = 1




@auth_router.post("/send_mail")
async def send_mail(emails: EmailModel):

    emails = emails.address
    html = "<h1>Welcome to the app<h1>"
    subject = "Welcome to our app"
    send_email.delay(emails, subject, html)

    #going to reeplace this with celery tasks
    # message = create_message(
    #     recipients=emails,
    #     subject="Welcome",
    #     body=html
    # )
    #
    # await mail.send_message(message)

    send_email.delay(emails,subject,html)
    return {"message": "Email Sent successfully"}



@auth_router.post("/signup",response_model=SignUpModel,
                  status_code=status.HTTP_201_CREATED)
async def create_user_account(user_data: UserCreateModel,bg_tasks:BackgroundTasks,
                              session: AsyncSession = Depends(get_session)):
    email = user_data.email

    user_exists = await user_service.user_exist(email, session)

    if user_exists:
        raise UserAlreadyExists()

    new_user = await user_service.create_user(user_data, session)

    token = create_url_safe_token({"email": email})
    link = f"http://{Config.DOMAIN}/api/v1/auth/verify/{token}"
    html = (f"<h1>Verify your Email</h1>"
                    f"<p>Please click this <a href={link}>link</a> to verify your email</p>")
    emails = [email]
    subject = "Verify Your Email"
    send_email.delay(emails, subject, html)
    # message = create_message(
    #     recipients=[email],
    #     subject="Verify your Email",
    #     body=html_message
    # )

    #instead of usingawait here we use a background task to help reduce wait time
    #await mail.send_message(message)
    #bg_tasks.add_task(mail.send_message,message)

    return {
        "message": "Account Created! Check Email to verify your account",
        "user": new_user
    }



@auth_router.get("/verify/{token}")
async def verify_user_account(token: str, session: AsyncSession=Depends(get_session)):
    token_data = decode_url_safe_token(token)

    user_email = token_data.get("email")

    if user_email:
        user = await user_service.get_user_by_email(user_email,session)

        if not user:
            raise UserNotFound

        await user_service.update_user(user,{"is_verified": True}, session)

        return JSONResponse(
            content={"message": "Account Verified Successfully"},
            status_code=status.HTTP_200_OK
        )

    return JSONResponse(
        content={"message": "Error occured during verificatio"},
        status_code=status.HTTP_403_FORBIDDEN
    )

@auth_router.post("/login")
async def login_users(login_data: UserLoginModel,
                      session: AsyncSession = Depends(get_session)):
    email = login_data.email
    password = login_data.password

    user = await user_service.get_user_by_email(email, session)

    if user is not None:
        password_valid = verify_password(password, user.password_hash)

        if password_valid:
            access_token = create_access_token(
                user_data={
                    "email": user.email,
                    "user_uid": str(user.uid),
                    "role": user.role
                }
            )
            refresh_token = create_access_token(
                user_data={
                    "email": user.email,
                    "user_uid": str(user.uid)
                },
                refresh=True,
                expiry=timedelta(days=REFRESH_TOKEN_EXPIRY)
            )

            return JSONResponse(
                content={
                    "message": "login successful",
                    "access_token": access_token,
                    "refresh_token": refresh_token,
                    "user":{
                        "email": user.email,
                        "user_uid": str(user.uid)
                    }
                }
            )

    raise InvalidDetails()

@auth_router.get("/refresh_token")
async def get_new_access_token(token_details: dict = Depends(RefreshTokenBearer())):

    expiry_timestamp = token_details["exp"]

    if datetime.fromtimestamp(expiry_timestamp) > datetime.now():
        new_access_token = create_access_token(
            user_data = token_details["user"]
        )
        return JSONResponse(
            content={
                "access_token": new_access_token
            }
        )

    raise InvalidToken()


@auth_router.get("/me", response_model=UserBooksModel)
async def get_current_user(user = Depends(get_current_user),
                       _bool=Depends(role_checker)):
    return user



@auth_router.get("/logout")
async def revoke_token(token_details: dict = Depends(AccessTokenBearer())):

    jti = token_details["jti"]

    await add_jti_to_blocklist(jti)

    return JSONResponse(
        content={
            "message": "Logged out successfully"
        },
        status_code=status.HTTP_200_OK
    )

"""
How to Handle Password Resets
1.Provide the email->password reset request
2.send the password reset link->
3.reset password->password reset confirmation
"""

@auth_router.post("/password_reset_request")
async def password_reset_request(email_data: PasswordResetModel):
    email = email_data.email

    token = create_url_safe_token({"email": email})

    link = f"http://{Config.DOMAIN}/api/v1/auth/password_reset_confirm/{token}"
    html_message = (f"<h1>Reset your password</h1>"
                    f"<p>Please click this <a href={link}>link</a> to reset your password</p>")

    message = create_message(
        recipients=[email],
        subject="Reset Your password",
        body=html_message
    )

    await send_email(message)

    return JSONResponse(
        content={
            "message": "Password reset link sent to your mail"
        },
        status_code=status.HTTP_200_OK
    )

@auth_router.post("/password_reset_confirm/{token}")
async def reset_password(token: str,passwords: PasswordResetConfirmModel,
                         session: AsyncSession=Depends(get_session)):

    new_password = passwords.new_password
    confirm_password = passwords.confirm_password

    if new_password != confirm_password:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail="Passwords do not match")

    token_data = decode_url_safe_token(token)

    user_email = token_data.get("email")

    if user_email:
        user = await user_service.get_user_by_email(user_email,session)

        if not user:
            raise UserNotFound

        password_hash = generate_passwd_hash(new_password)
        await user_service.update_user(user,{"password_hash": password_hash}, session)

        return JSONResponse(
            content={"message": "Password Reset Successful"},
            status_code=status.HTTP_200_OK
        )

    return JSONResponse(
        content={"message": "Error occured during Password Reset"},
        status_code=status.HTTP_403_FORBIDDEN
    )

#celery are better batteries included solution than backgroundtasks. they help for
#scenarious where we have multiple backgroundtasks running on same server
#install celery -> pip install celery