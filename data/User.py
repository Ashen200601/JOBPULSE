from sqlalchemy import Column, Integer, String

from database.connection import Base


class User(Base):

    __tablename__ = "users"

    id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    email = Column(
        String(100),
        nullable=False
    )

    age = Column(
        Integer
    )

    course = Column(
        String(100)
    )


    
    password = Column(
        String(100)
    )