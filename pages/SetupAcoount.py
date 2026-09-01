import streamlit as st
import os

from datetime import date

from database.connection import SessionLocal
from sqlalchemy.orm import joinedload
from data.Specilizations import Specilizations
from data.UserProfile import UserProfile
from components.navbar import navbar


if not st.session_state.get("logged_in", False):

    st.switch_page("pages/LoginPage.py")


if st.session_state.get("user_role") == "employer":

    st.switch_page("pages/CompanyProfile.py")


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



st.title("Setup Your Account")

st.write(
    "Complete your profile so we can personalize "
    "your JOB PULSE experience."
)


with st.form("account_setup"):

    name = st.text_input(
        "Full Name",
        value=profile.name if profile else ""
    )

    birthday = st.date_input(
        "Birthday",
        value=(
            profile.birthday
            if profile
            else date(2000, 1, 1)
        ),
        min_value=date(1950, 1, 1),
        max_value=date.today()
    )

    specialization_names = st.multiselect(
        "Specializations",
        options=list(specialization_options.keys()),
        default=[
            name
            for name in current_specialization_names
            if name in specialization_options
        ],
        placeholder="Select one or more specializations"
    )

    address = st.text_area(
        "Address",
        value=profile.address if profile else "",
        placeholder="Enter your address"
    )

    profile_photo = st.file_uploader(
        "Profile Photo",
        type=["jpg", "jpeg", "png"]
    )

    submit = st.form_submit_button(
        "Update Profile" if profile else "Save Profile"
    )



if submit:

    if not name:

        st.error("Please enter your name.")

    elif not specialization_names:

        st.error("Please select at least one specialization.")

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




            if profile_photo:

                upload_dir = "uploads/profile_photos"

                os.makedirs(
                    upload_dir,
                    exist_ok=True
                )

                file_extension = os.path.splitext(
                    profile_photo.name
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
                        profile_photo.getbuffer()
                    )



            selected_specializations = db.query(
                Specilizations
            ).filter(
                Specilizations.id.in_(selected_ids)
            ).all()



            if profile:

                profile.name = name

                profile.birthday = birthday

                profile.address = address

                profile.profile_photo = photo_path

                profile.specializations = (
                    selected_specializations
                )




            else:

                profile = UserProfile(

                    user_id=user_id,

                    name=name,

                    birthday=birthday,

                    address=address,

                    profile_photo=photo_path
                )

                profile.specializations = (
                    selected_specializations
                )

                db.add(profile)


            db.commit()

            st.success(
                "Your profile has been successfully saved!"
            )

        except Exception as e:

            db.rollback()

            st.error(
                f"Error saving profile: {e}"
            )

        finally:

            db.close()
