import streamlit as st

from datetime import date

from database.connection import Base, engine, SessionLocal
from data.Role import Role
from data.User import User
from data.UserProfile import UserProfile
from data.Specilizations import Specilizations
from data.data import seed_roles
from service.User_service import user_register
from components.style import apply_style


apply_style()


st.title("JOB PULSE Sign Up")

st.write("Create your account to get started")


Base.metadata.create_all(bind=engine)

seed_roles()

db = SessionLocal()

roles = db.query(Role).order_by(Role.id).all()

specializations = db.query(
    Specilizations
).filter_by(
    status=2
).all()

db.close()


role_options = {
    role.name: role.id
    for role in roles
}

specialization_options = {
    specialization.name: specialization.id
    for specialization in specializations
}


# Selected outside the form so the personal-info fields below can react
# to it immediately (widgets inside a form only update on submit).
role_name = st.selectbox(
    "I am a",
    options=list(role_options.keys()),
    index=None,
    placeholder="Select your role"
)

is_employer = role_name == "employer"


with st.form("register_form"):

    email = st.text_input(
        "Email"
    )

    password = st.text_input(
        "Password",
        type="password"
    )

    if is_employer:

        st.info(
            "You'll set up your company profile after signing in."
        )

        full_name = None
        birthday = None
        nic = None
        specialization_names = []

    else:

        full_name = st.text_input(
            "Full Name"
        )

        birthday = st.date_input(
            "Birthday",
            value=date(2000, 1, 1),
            min_value=date(1950, 1, 1),
            max_value=date.today()
        )

        nic = st.text_input(
            "NIC (optional)"
        )

        specialization_names = st.multiselect(
            "Specializations",
            options=list(specialization_options.keys()),
            placeholder="Select one or more specializations"
        )

    register_button = st.form_submit_button(
        "Sign Up"
    )


if register_button:

    if not email or not password:

        st.error(
            "Please enter your email and password."
        )

    elif not role_name:

        st.error(
            "Please select your role."
        )

    elif not is_employer and not full_name:

        st.error(
            "Please enter your full name."
        )

    elif not is_employer and not specialization_names:

        st.error(
            "Please select at least one specialization."
        )

    else:

        user = user_register(
            email=email,
            password=password,
            full_name=full_name,
            birthday=birthday,
            nic=(nic.strip() or None) if nic else None,
            role_id=role_options[role_name],
            specialization_ids=[
                specialization_options[name]
                for name in specialization_names
            ]
        )

        if user:

            st.success(
                "Your account has been created! Please log in. 🎉"
            )

            st.switch_page("pages/LoginPage.py")

        else:

            st.error(
                "Could not create the account. "
                "This email may already be registered."
            )


st.divider()

st.write("Already have an account?")

if st.button("Go to Login"):

    st.switch_page("pages/LoginPage.py")
