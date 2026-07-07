

from sqlmodel import SQLModel, Field, Column, Relationship
import sqlalchemy.dialects.postgresql as pg #this would alow us access get access all the field types
from datetime import datetime, date #for our datetime
from uuid import UUID #for our unique id in the database
import uuid
from typing import Optional, List




#setup our database models for our users

class User(SQLModel, table=True):
    __tablename__ = "users"

    uid: uuid.UUID = Field(
        sa_column=Column(
            pg.UUID,
            nullable=False,
            primary_key=True,
            default=uuid.uuid4
        )
    )
    username: str
    email: str
    first_name: str
    last_name: str
    role: str = Field(sa_column=Column(
        pg.VARCHAR, nullable=False, server_default="user"
    ))
    is_verified: bool = Field(default=False)
    #using alembic to add password field, #the exclude argument is a boolean that
    #specifies wether a field should be serialized, ie when we are returning in json
    #it hashes or hides
    password_hash: str = Field(exclude=True)
    created_at: datetime = Field(sa_column=Column(pg.TIMESTAMP,default=datetime.now))
    updated_at: datetime = Field(sa_column=Column(pg.TIMESTAMP,default=datetime.now))
    books: List["Book"] = Relationship(back_populates="user",
                                              sa_relationship_kwargs={
                                                  "lazy": "selectin"
                                              })
    reviews: List["Review"] = Relationship(back_populates="user",
                                       sa_relationship_kwargs={
                                           "lazy": "selectin"
                                       })


    def __repr__(self):
        return f"<User {self.username}>"

#we can setup alembic for data migration
#pip install alembic, and to confirm it has been installed-> alembic --help
#now create a migration environment(env)-> alembic init -t(template) async migrations
#A versions folder or directory would be created in the migrations folder that would be used to
#to track our database changes, the env file is the entry point to alembic
#alembic.ini is the main configuration file used by alembic to make changes and all migrations
#are done inside it



#This would be like a model  for our postgres database
#We can extablish a relationship between our users and book table by establishing a
#foreign key which is name_of_users_table.name_of_id



class Book(SQLModel,table=True):
    __tablename__ = "books"

    uid: UUID = Field(
        sa_column=Column(
            pg.UUID,
            nullable=False,
            primary_key=True,
            default=uuid.uuid4
        )
    ) #for accessing a specific unique id
    title: str
    author: str
    publisher: str
    publish_date: date
    page_count: int
    language: str
    user_uid: Optional[uuid.UUID] = Field(default=None,foreign_key="users.uid")
    created_at: datetime = Field(sa_column=Column(pg.TIMESTAMP,default=datetime.now))
    updated_at: datetime = Field(sa_column=Column(pg.TIMESTAMP,default=datetime.now))
    #we can have a reverse relationship that would make it easy to access the user who
    #created a certain book as well as the books that belong to the user. below
    user: Optional["User"] = Relationship(back_populates="books")
    reviews: List["Review"] = Relationship(back_populates="book",
                                           sa_relationship_kwargs={
                                               "lazy": "selectin"
                                           })

    #we create a method responsible for giving us a string representation of the
    #book object we've stored in our database
    def __repr__(self):  #a magic method or a dunder(double underscore)method
        return f"<Book {self.title}>"



#We have created our database schema, Now we need a way to create this in our database
#and we can do it using our lifespan event, we would be using our metadata to be present
#on our sqlmodel, the metadata is simply the data about the database and we define any
#class with the sqlmodel, we get access to the metadata present in our sqlmodel class
#and whatever class is being defined is going to be done by calling a specific method
#called the create_all() method

#Now lets create our Reviews table
class Review(SQLModel, table=True):
    __tablename__ = "reviews"

    uid: UUID = Field(
        sa_column=Column(
            pg.UUID,
            nullable=False,
            primary_key=True,
            default=uuid.uuid4
        )
    )
    rating: int = Field(lt=5)
    review_text: str
    user_uid: Optional[uuid.UUID] = Field(default=None, foreign_key="users.uid")
    book_uid: Optional[uuid.UUID] = Field(default=None, foreign_key="books.uid")
    created_at: datetime = Field(sa_column=Column(pg.TIMESTAMP, default=datetime.now))
    updated_at: datetime = Field(sa_column=Column(pg.TIMESTAMP, default=datetime.now))
    user: Optional[User] = Relationship(back_populates="reviews")
    book: Optional[Book] = Relationship(back_populates="reviews")

    def __repr__(self):  #a magic method or a dunder(double underscore)method
        return f"<Review for {self.book_uid} by user {self.user_uid}>"