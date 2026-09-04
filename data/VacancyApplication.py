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


class VacancyApplication(Base):

    __tablename__ = "vacancy_applications"

    id = Column(
        Integer,
        primary_key=True,
        autoincrement=True
    )

    vacancy_id = Column(
        Integer,
        ForeignKey("vacancies.id"),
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

    # pending / accepted / rejected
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

    vacancy = relationship(
        "Vacancy",
        back_populates="applications"
    )

    employee = relationship(
        "User"
    )

    __table_args__ = (
        UniqueConstraint(
            "vacancy_id",
            "employee_id",
            name="uq_vacancy_application"
        ),
    )
