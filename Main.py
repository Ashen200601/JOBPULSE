import streamlit as st

from database.connection import Base, engine
from data.User import User

Base.metadata.create_all(bind=engine)

st.title("JOB PULSE")
st.success("Database connected!")