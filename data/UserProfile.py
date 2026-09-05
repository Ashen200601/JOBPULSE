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

    # personal fields — only used for non-employer roles;
    # employers use the company_* fields instead
    name = Column(
        String(150)
    )

    birthday = Column(
        Date
    )

    nic = Column(
        String(20)
    )

    gender = Column(
        String(10)
    )

    # employee-only: "Student" or "Employee"
    employment_status = Column(
        String(20)
    )

    # employee-only, set when employment_status is "Student"
    institution = Column(
        String(200)
    )

    address = Column(
        String(500)
    )

    profile_photo = Column(
        String(500)
    )

    company_name = Column(
        String(200)
    )

    company_description = Column(
        String(1000)
    )

    company_website = Column(
        String(300)
    )

    company_location = Column(
        String(200)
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
