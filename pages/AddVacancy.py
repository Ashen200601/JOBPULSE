from datetime import datetime

import streamlit as st
import os

from database.connection import SessionLocal
from data.UserProfile import UserProfile
from data.Specilizations import Specilizations
from data.Vacancy import Vacancy
from components.navbar import navbar


EMPLOYMENT_TYPES = [
    "Full-time",
    "Part-time",
    "Contract",
    "Internship"
]


if not st.session_state.get("logged_in", False):

    st.switch_page("pages/LoginPage.py")


if st.session_state.get("user_role") != "employer":

    st.switch_page("pages/Account.py")


user_id = st.session_state["user_id"]

navbar()

db = SessionLocal()

profile = db.query(UserProfile).filter(
    UserProfile.user_id == user_id
).first()

specializations = db.query(
    Specilizations
).filter_by(
    status=2
).all()

db.close()


specialization_options = {
    specialization.name: specialization.id
    for specialization in specializations
}


st.title("Post a Vacancy")


if not profile or not profile.company_name:

    st.warning(
        "Set up your company profile before posting a vacancy."
    )

    if st.button("Go to Company Profile"):

        st.switch_page("pages/CompanyProfile.py")

else:

    st.write(
        f"Posting as **{profile.company_name}**"
    )

    with st.form("create_vacancy"):

        title = st.text_input(
            "Title / Position"
        )

        description = st.text_area(
            "Description",
            placeholder="Describe the role..."
        )

        requirements = st.text_area(
            "Requirements",
            placeholder="Skills, experience, qualifications..."
        )

        specialization_names = st.multiselect(
            "Specializations",
            options=list(specialization_options.keys()),
            placeholder="Select one or more specializations"
        )

        col1, col2 = st.columns(2)

        with col1:

            location = st.text_input(
                "Location"
            )

        with col2:

            employment_type = st.selectbox(
                "Employment Type",
                options=EMPLOYMENT_TYPES,
                index=None,
                placeholder="Select type"
            )

        salary_range = st.text_input(
            "Salary Range (optional)",
            placeholder="e.g. 150,000 - 200,000"
        )

        vacancy_image = st.file_uploader(
            "Image",
            type=["jpg", "jpeg", "png"]
        )

        submit = st.form_submit_button(
            "Publish Vacancy"
        )


    if submit:

        if not title:

            st.error("Please enter a title.")

        elif not description.strip():

            st.error("Please enter a description.")

        elif not specialization_names:

            st.error("Please select at least one specialization.")

        else:

            db = SessionLocal()

            try:

                image_path = None

                if vacancy_image:

                    upload_dir = "uploads/vacancies"

                    os.makedirs(
                        upload_dir,
                        exist_ok=True
                    )

                    file_name = (
                        f"{user_id}_"
                        f"{vacancy_image.name}"
                    )

                    image_path = os.path.join(
                        upload_dir,
                        file_name
                    )

                    with open(
                        image_path,
                        "wb"
                    ) as file:

                        file.write(
                            vacancy_image.getbuffer()
                        )

                selected_ids = [
                    specialization_options[name]
                    for name in specialization_names
                ]

                vacancy = Vacancy(
                    user_id=user_id,
                    title=title,
                    description=description,
                    requirements=requirements.strip() or None,
                    location=location.strip() or None,
                    employment_type=employment_type,
                    salary_range=salary_range.strip() or None,
                    image_path=image_path,
                    status=1,
                    created_at=datetime.now()
                )

                vacancy.specializations = db.query(
                    Specilizations
                ).filter(
                    Specilizations.id.in_(selected_ids)
                ).all()

                db.add(vacancy)

                db.commit()

                st.success(
                    "Vacancy published successfully"
                )

                st.switch_page("pages/Account.py")

            except Exception as e:

                db.rollback()

                st.error(
                    f"Error creating vacancy: {e}"
                )

            finally:

                db.close()
