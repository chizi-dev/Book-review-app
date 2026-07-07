
#this would be responsible for sending emails
#pip install fastapi-mail

from fastapi_mail import FastMail, ConnectionConfig, MessageSchema, MessageType
from .config import Config
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent

mail_config = ConnectionConfig(
    MAIL_USERNAME = Config.MAIL_USERNAME,
    MAIL_PASSWORD =Config.MAIL_PASSWORD,
    MAIL_FROM = Config.MAIL_FROM,
    MAIL_PORT = 465,
    MAIL_SERVER = Config.MAIL_SERVER,
    MAIL_FROM_NAME = Config.MAIL_FROM_NAME,
    MAIL_STARTTLS = False,
    MAIL_SSL_TLS = True,
    USE_CREDENTIALS = True,
    VALIDATE_CERTS = True,
    TEMPLATE_FOLDER = Path(BASE_DIR, "templates") #create template folder
)

mail = FastMail(
    config=mail_config
)

def create_message(recipients: list[str],subject: str, body: str):

    message = MessageSchema(
        recipients = recipients,
        subject = subject,
        body = body,
        subtype = MessageType.html
    )

    return message

async def send_email(message: MessageSchema):
    try:
        await mail.send_message(message)
        print("Email sent Successfully")
    except Exception as e:
        print(f"Email failed to send: {e}")



#pip install itsdangerous