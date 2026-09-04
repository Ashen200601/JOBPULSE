from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship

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

    age = Column(Integer)

    course = Column(String(100))

    role_id = Column(
        Integer,
        ForeignKey("roles.id")
    )

    password = Column(String(100))

    points = Column(
        Integer,
        default=0
    )

    # separate from `points` — earned from gig tasks, not posts
    freelancer_points = Column(
        Integer,
        default=0
    )

    role = relationship(
        "Role",
        back_populates="users"
    )

    profile = relationship(
        "UserProfile",
        back_populates="user",
        uselist=False
    )

    posts = relationship(
        "Post",
        back_populates="user"
    )

    vacancies = relationship(
        "Vacancy",
        back_populates="user"
    )

    gigs = relationship(
        "Gig",
        back_populates="user"
    )