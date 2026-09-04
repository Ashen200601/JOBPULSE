from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    Table,
    UniqueConstraint
)
from sqlalchemy.orm import relationship
from datetime import datetime

from database.connection import Base


gig_specializations = Table(
    "gig_specializations",
    Base.metadata,
    Column(
        "id",
        Integer,
        primary_key=True,
        autoincrement=True
    ),
    Column(
        "gig_id",
        Integer,
        ForeignKey("gigs.id"),
        nullable=False
    ),
    Column(
        "specialization_id",
        Integer,
        ForeignKey("specializations.id"),
        nullable=False
    ),
    UniqueConstraint(
        "gig_id",
        "specialization_id",
        name="uq_gig_specialization"
    )
)


class Gig(Base):

    __tablename__ = "gigs"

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

    title = Column(
        String(200),
        nullable=False
    )

    description = Column(
        Text,
        nullable=False
    )

    # free-form so freelancers can write "5,000" or "from 3,000 / project"
    price = Column(
        String(100),
        nullable=False
    )

    delivery_time = Column(
        String(100)
    )

    # one of data.data.GIG_CATEGORIES
    category = Column(
        String(100)
    )

    image_path = Column(
        String(500)
    )

    # 1 = active, 0 = paused
    status = Column(
        Integer,
        default=1,
        nullable=False
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    user = relationship(
        "User",
        back_populates="gigs"
    )

    specializations = relationship(
        "Specilizations",
        secondary=gig_specializations
    )
