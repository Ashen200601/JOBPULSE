from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey
)
from sqlalchemy.orm import relationship
from datetime import datetime

from database.connection import Base


class Post(Base):

    __tablename__ = "posts"

    id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    content = Column(
        Text,
        nullable=False
    )

    image_path = Column(
        String(500)
    )

    specialization_id = Column(
        Integer,
        ForeignKey("specializations.id")
    )

    # Professional Qualification / Professional Experience /
    # Self Development / Entertainment — see data.data.CATEGORY_POINTS
    category = Column(
        String(50)
    )

    # points this post earned toward the author's total, kept for display
    points_awarded = Column(
        Integer,
        default=0
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    user = relationship(
        "User",
        back_populates="posts"
    )

    specialization = relationship(
        "Specilizations"
    )