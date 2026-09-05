import streamlit as st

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
from service.User_service import user_Login
from components.style import apply_style


apply_style()


st.title("JOB PULSE Login")

st.write("Login to your account")


with st.form("login_form"):

    email = st.text_input(
        "Email"
    )

    password = st.text_input(
        "Password",
        type="password"
    )

    login_button = st.form_submit_button(
        "Login"
    )


if login_button:

    if not email or not password:

        st.error(
            "Please enter your email and password."
        )

    else:

        user = user_Login(
            email,
            password
        )

        if user:

            st.session_state["logged_in"] = True
            st.session_state["user_id"] = user.id
            st.session_state["user_email"] = user.email
            st.session_state["user_role"] = (
                user.role.name if user.role else None
            )

            st.success(
                f"Welcome {user.email}! 🎉"
            )

            st.switch_page("Main.py")

        else:

            st.error(
                "Invalid email or password."
            )


st.divider()

st.write("Don't have an account?")

if st.button("Sign Up"):

    st.switch_page("pages/RegisterPage.py")