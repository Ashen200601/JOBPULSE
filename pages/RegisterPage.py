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


st.markdown(
    """
    <style>
        .register-kicker {
            display: inline-block;
            padding: 0.3rem 0.9rem;
            border-radius: 999px;
            background: #1F1F1F;
            border: 1px solid #3A3A3A;
            color: #93C5FD;
            font-size: 0.75rem;
            font-weight: 600;
            letter-spacing: 0.6px;
            text-transform: uppercase;
        }

        .register-header {
            text-align: center;
            padding: 1.5rem 0 0.5rem;
        }

        .register-title {
            font-size: 2rem;
            font-weight: 700;
            color: #F3F7FC;
            margin-top: 0.6rem;
        }

        .register-subtitle {
            font-size: 0.95rem;
            color: #A8A8A8;
            margin-top: 0.3rem;
        }

        .st-key-register_card div[data-testid="stVerticalBlockBorderWrapper"] {
            padding: 0.5rem 0.5rem;
        }

        .st-key-register_card [data-testid="stFormSubmitButton"] button {
            width: 100%;
            padding: 0.7rem;
            font-size: 1rem;
            margin-top: 0.5rem;
        }
    </style>

    <div class="register-header">
        <span class="register-kicker">Join JobPulse</span>
        <div class="register-title">Create Your Account</div>
        <div class="register-subtitle">
            Internships, gigs, and hiring — all in one place.
        </div>
    </div>
    """,
    unsafe_allow_html=True
)


_, mid_col, _ = st.columns([1, 1.5, 1])

with mid_col:

    with st.container(key="register_card"):

        with st.container(border=True):

            role_name = st.selectbox(
                "I am a",
                options=list(role_options.keys()),
                index=None,
                placeholder="Select your role"
            )

            is_employer = role_name == "employer"

            is_employee = role_name == "employee"
            


            employment_status = None

            if is_employee:

                employment_status = st.selectbox(
                    "Status",
                    options=["Student", "Employee"],
                    index=None,
                    placeholder="Select your status"
                )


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
                    gender = None
                    birthday = None
                    nic = None
                    employment_status = None
                    institution = None
                    specialization_names = []

                else:

                    full_name = st.text_input(
                        "Full Name"
                    )

                    gender = st.radio(
                        "Gender",
                        options=["Male", "Female"],
                        index=None,
                        horizontal=True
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

                    if employment_status == "Student":

                        institution = st.text_input(
                            "University / School"
                        )

                    else:

                        institution = None

                agree_to_terms = st.checkbox(
                    "I agree to the Terms of Service and Privacy Policy"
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

                elif is_employee and not employment_status:

                    st.error(
                        "Please select your status."
                    )

                elif (
                    is_employee
                    and employment_status == "Student"
                    and not institution
                ):

                    st.error(
                        "Please enter your university or school."
                    )

                elif not agree_to_terms:

                    st.error(
                        "Please agree to the Terms of Service and Privacy Policy."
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
                        ],
                        gender=gender,
                        employment_status=employment_status,
                        institution=(
                            institution.strip() or None
                        ) if institution else None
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


        st.write("")

        login_left, login_right = st.columns([1.3, 1])

        with login_left:

            st.write("Already have an account?")

        with login_right:

            if st.button(
                "Go to Login",
                use_container_width=True
            ):

                st.switch_page("pages/LoginPage.py")
