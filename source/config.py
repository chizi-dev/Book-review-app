#config would be responsible for allowing us read our .env file
#and connect to our database using sqlmodel or sqlalchemy

from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    DATABASE_URL: str
    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str
    #REDIS_HOST: str = "localhost"
    #REDIS_PORT: int = 6379
    REDIS_URL: str = "redis://localhost:6379/0" #database is 0
    MAIL_USERNAME: str
    MAIL_PASSWORD: str
    MAIL_FROM: str
    MAIL_PORT: int
    MAIL_SERVER: str
    MAIL_FROM_NAME: str
    MAIL_STARTTLS: bool = True
    MAIL_SSL_TLS: bool = False
    USE_CREDENTIALS: bool = True
    VALIDATE_CERTS: bool = True
    DOMAIN: str

    model_config = SettingsConfigDict(
        env_file = ".env",
        extra = "ignore" #ignore every other attribute from being read
    )

Config = Settings()

#setup celery here using a broker in this case Redis
broker_url = Config.REDIS_URL
#we setup a result backend to keep results from the task
result_backend = Config.REDIS_URL




#use another class to tell pydantic where it'd get our Settings
#import SettingsConfigDict
#model_config=it would be a dictionary that would allow us to change the configuration
#of a specific pydantic model
#Every class that is a pydantic model would have a model_config
#