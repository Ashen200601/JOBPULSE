import streamlit as st
st.switch_page("pages/landing.py")

from database.connection import Base, engine
from data.Role import Role
from data.User import User
from data.Specilizations import Specilizations
from data.UserProfile import UserProfile
from data.Post import Post
from data.Vacancy import Vacancy
from data.VacancyApplication import VacancyApplication
from data.Gig import Gig
from data.GigOrder import GigOrder
from data.CVRequest import CVRequest
from data.data import seed_roles
from components.navbar import navbar

Base.metadata.create_all(bind=engine)

seed_roles()

navbar()

st.title("JOB PULSE")
st.success("Database connected!")
