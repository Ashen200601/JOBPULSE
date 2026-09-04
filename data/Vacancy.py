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


vacancy_specializations = Table(
    "vacancy_specializations",
    Base.metadata,
    Column(
        "id",
        Integer,
        primary_key=True,
        autoincrement=True
    ),
    Column(
        "vacancy_id",
        Integer,
        ForeignKey("vacancies.id"),
        nullable=False
    ),
    Column(
        "specialization_id",
        Integer,
        ForeignKey("specializations.id"),
        nullable=False
    ),
    UniqueConstraint(
        "vacancy_id",
        "specialization_id",
        name="uq_vacancy_specialization"
    )
)


class Vacancy(Base):

    __tablename__ = "vacancies"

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

    requirements = Column(
        Text
    )

    location = Column(
        String(200)
    )

    employment_type = Column(
        String(50)
    )

    salary_range = Column(
        String(100)
    )

    image_path = Column(
        String(500)
    )

    # 1 = active, 0 = closed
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
        back_populates="vacancies"
    )

    specializations = relationship(
        "Specilizations",
        secondary=vacancy_specializations
    )

    applications = relationship(
        "VacancyApplication",
        back_populates="vacancy"
    )
