from sqlalchemy import Column, Integer, String, Date, ForeignKey
from sqlalchemy.orm import relationship

from database.connection import Base


class UserProfile(Base):

    __tablename__ = "user_profiles"

    id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        unique=True
    )

    name = Column(
        String(150),
        nullable=False
    )

    birthday = Column(
        Date,
        nullable=False
    )

    specialization_id = Column(
        Integer,
        ForeignKey("specializations.id"),
        nullable=False
    )

    address = Column(
        String(500)
    )

    profile_photo = Column(
        String(500)
    )

    user = relationship(
        "User",
        back_populates="profile"
    )

    specialization = relationship(
        "Specilizations"
    )