import streamlit as st

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base


DB = st.secrets["database"]

DATABASE_URL = (
    f"postgresql+psycopg2://"
    f"{DB['username']}:{DB['password']}"
    f"@{DB['host']}:{DB['port']}/{DB['database']}"
)

engine = create_engine(
    DATABASE_URL,
    echo=True
)

SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)

Base = declarative_base()


# Every page imports SessionLocal/engine/Base from this module before
# running any query, so importing every mapped model here — after Base
# is defined — guarantees SQLAlchemy's mapper registry is always fully
# populated before configure_mappers() ever runs. Without this, whichever
# page happens to trigger the first query in a fresh process determines
# which models are registered, and a page that only imports a subset of
# models can permanently break mapper configuration for every other page
# in that same process (a restart was otherwise required to recover).
from data.Role import Role  # noqa: E402
from data.User import User  # noqa: E402
from data.UserProfile import UserProfile  # noqa: E402
from data.Specilizations import Specilizations  # noqa: E402
from data.Post import Post  # noqa: E402
from data.Vacancy import Vacancy  # noqa: E402
from data.VacancyApplication import VacancyApplication  # noqa: E402
from data.Gig import Gig  # noqa: E402
from data.GigOrder import GigOrder  # noqa: E402
from data.CVRequest import CVRequest  # noqa: E402