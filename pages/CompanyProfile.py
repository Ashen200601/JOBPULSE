import streamlit as st
import os

from database.connection import SessionLocal
from sqlalchemy.orm import joinedload
from data.Specilizations import Specilizations
from data.UserProfile import UserProfile
from components.navbar import navbar


if not st.session_state.get("logged_in", False):

    st.switch_page("pages/LoginPage.py")


if st.session_state.get("user_role") != "employer":

    st.switch_page("pages/Account.py")


user_id = st.session_state["user_id"]


navbar()

db = SessionLocal()

profile = db.query(UserProfile).options(
    joinedload(UserProfile.specializations)
).filter(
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

current_specialization_names = (
    [
        specialization.name
        for specialization in profile.specializations
    ]
    if profile
    else []
)


st.title("Company Profile")

st.write(
    "Tell job seekers about your company. "
    "A company name is required before you can post a vacancy."
)


with st.form("company_profile"):

    company_name = st.text_input(
        "Company Name",
        value=profile.company_name if profile else ""
    )

    company_location = st.text_input(
        "Location",
        value=profile.company_location if profile else ""
    )

    company_website = st.text_input(
        "Website",
        value=profile.company_website if profile else ""
    )

    company_description = st.text_area(
        "About the Company",
        value=profile.company_description if profile else "",
        placeholder="What your company does, culture, mission..."
    )

    specialization_names = st.multiselect(
        "Specializations",
        options=list(specialization_options.keys()),
        default=[
            name
            for name in current_specialization_names
            if name in specialization_options
        ],
        placeholder="Select the fields your company hires for"
    )

    company_logo = st.file_uploader(
        "Company Logo",
        type=["jpg", "jpeg", "png"]
    )

    submit = st.form_submit_button(
        "Save Company Profile"
    )


if submit:

    if not company_name:

        st.error("Please enter your company name.")

    else:

        selected_ids = [
            specialization_options[specialization_name]
            for specialization_name in specialization_names
        ]

        db = SessionLocal()

        try:

            profile = db.query(UserProfile).filter(
                UserProfile.user_id == user_id
            ).first()

            photo_path = (
                profile.profile_photo
                if profile
                else None
            )

            if company_logo:

                upload_dir = "uploads/profile_photos"

                os.makedirs(
                    upload_dir,
                    exist_ok=True
                )

                file_extension = os.path.splitext(
                    company_logo.name
                )[1]

                file_name = (
                    f"{user_id}{file_extension}"
                )

                photo_path = os.path.join(
                    upload_dir,
                    file_name
                )

                with open(
                    photo_path,
                    "wb"
                ) as file:

                    file.write(
                        company_logo.getbuffer()
                    )

            selected_specializations = db.query(
                Specilizations
            ).filter(
                Specilizations.id.in_(selected_ids)
            ).all()

            if profile:

                profile.company_name = company_name

                profile.company_location = company_location

                profile.company_website = company_website

                profile.company_description = company_description

                profile.profile_photo = photo_path

                profile.specializations = (
                    selected_specializations
                )

            else:

                profile = UserProfile(

                    user_id=user_id,

                    company_name=company_name,

                    company_location=company_location,

                    company_website=company_website,

                    company_description=company_description,

                    profile_photo=photo_path
                )

                profile.specializations = (
                    selected_specializations
                )

                db.add(profile)

            db.commit()

            st.success(
                "Company profile saved!"
            )

        except Exception as e:

            db.rollback()

            st.error(
                f"Error saving company profile: {e}"
            )

        finally:

            db.close()
