from sqlalchemy import Column, Integer, String

from database.connection import Base


class Specilizations(Base):

    __tablename__ = "specializations"

    id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    name  = Column(
        String(100),
        nullable=False
    )

    status = Column(
        Integer
    )
