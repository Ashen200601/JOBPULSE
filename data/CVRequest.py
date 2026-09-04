from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    DateTime,
    ForeignKey,
    UniqueConstraint
)
from sqlalchemy.orm import relationship
from datetime import datetime

from database.connection import Base


class CVRequest(Base):

    __tablename__ = "cv_requests"

    id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    employer_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    employee_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False
    )

    message = Column(
        Text
    )

    # pending / accepted / declined
    status = Column(
        String(20),
        default="pending",
        nullable=False
    )

    created_at = Column(
        DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    employer = relationship(
        "User",
        foreign_keys=[employer_id]
    )

    employee = relationship(
        "User",
        foreign_keys=[employee_id]
    )

    __table_args__ = (
        UniqueConstraint(
            "employer_id",
            "employee_id",
            name="uq_cv_request"
        ),
    )
