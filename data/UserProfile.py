from sqlalchemy import (
    Column,
    Integer,
    String,
    Date,
    ForeignKey,
    Table,
    UniqueConstraint
)
from sqlalchemy.orm import relationship

from database.connection import Base


profile_specializations = Table(
    "profile_specializations",
    Base.metadata,
    Column(
        "id",
        Integer,
        primary_key=True,
        autoincrement=True
    ),
    Column(
        "user_profile_id",
        Integer,
        ForeignKey("user_profiles.id"),
        nullable=False
    ),
    Column(
        "specialization_id",
        Integer,
        ForeignKey("specializations.id"),
        nullable=False
    ),
    UniqueConstraint(
        "user_profile_id",
        "specialization_id",
        name="uq_profile_specialization"
    )
)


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

    nic = Column(
        String(20)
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

    specializations = relationship(
        "Specilizations",
        secondary=profile_specializations,
        back_populates="profiles"
    )
