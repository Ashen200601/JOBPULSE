from sqlalchemy import Column, Integer, String
from sqlalchemy.orm import relationship

from database.connection import Base
from data.UserProfile import profile_specializations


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

    profiles = relationship(
        "UserProfile",
        secondary=profile_specializations,
        back_populates="specializations"
    )
