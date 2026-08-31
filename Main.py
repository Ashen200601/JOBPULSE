import streamlit as st

from database.connection import Base, engine
from data.User import User
from data.Specilizations import Specilizations
from data.UserProfile import UserProfile
from data.Post import Post
from components.navbar import navbar

Base.metadata.create_all(bind=engine)

navbar()

st.title("JOB PULSE")
st.success("Database connected!")