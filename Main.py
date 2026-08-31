import streamlit as st
st.switch_page("pages/landing.py")

from database.connection import Base, engine
from data.User import User

Base.metadata.create_all(bind=engine)

st.title("JOB PULSE")
st.success("Database connected!")