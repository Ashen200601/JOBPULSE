from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Date,
    DateTime,
    ForeignKey
)
from sqlalchemy.orm import relationship
from datetime import datetime

from database.connection import Base


class GigOrder(Base):

    __tablename__ = "gig_orders"

    id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    gig_id = Column(
        Integer,
        ForeignKey("gigs.id"),
        nullable=False
    )

    # the job giver (an employee or an employer)
    client_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    # the freelancer who owns the gig
    freelancer_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    description = Column(
        Text,
        nullable=False
    )

    contact_no = Column(
        String(50)
    )

    notes = Column(
        Text
    )

    # pending -> accepted -> started -> delivered -> completed
    # (freelancer can set "declined" from pending)
    status = Column(
        String(20),
        default="pending",
        nullable=False
    )

    start_date = Column(
        Date
    )

    end_date = Column(
        Date
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    gig = relationship(
        "Gig"
    )

    client = relationship(
        "User",
        foreign_keys=[client_id]
    )

    freelancer = relationship(
        "User",
        foreign_keys=[freelancer_id]
    )
