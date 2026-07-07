
#We would be seeting up our database engine here to connect to our database
from sqlmodel import text, SQLModel
from sqlalchemy.ext.asyncio import create_async_engine,async_sessionmaker
from sqlmodel.ext.asyncio.session import AsyncSession
from sqlalchemy.orm import sessionmaker
from source.database.models import Book
from source.config import Config
from typing import AsyncGenerator


#the engine is the object that manages actual connection to our database
engine = create_async_engine(
    url=Config.DATABASE_URL,
    echo=False #if echo=True then then you'd see all log sql statement in the terminal
)

#the echo attribute is going to allow us to see all our sql that would be logged on
#every transaction in our database

#fastapi allows us to connect the database when our application is starting, it helps
#us make a task run when it is starting using a lifeSpan Event

#now create a connection to our database and keep that connection for as long as our
#app is running
async def init_db():
    async with engine.begin() as conn:
        # statement = text("SELECT 'hello';")
        #
        # result = await conn.execute(statement)
        # print(result.all())
        await conn.run_sync(SQLModel.metadata.create_all)

#create a dependency by importing async session and use sqlalchemy session maker class
async def get_session()->AsyncGenerator[AsyncSession,None]:
    # we need to bind the session to our engine
    session_factory = async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False
    )
    async with session_factory() as session:
        yield session
    #This ensures our session is automatically closed after the request finishes even
    #if an error occurs