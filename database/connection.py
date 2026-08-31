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