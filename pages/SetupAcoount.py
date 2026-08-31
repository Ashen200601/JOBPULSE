import streamlit as st
import os

from datetime import date

from database.connection import SessionLocal
from data.Specilizations import Specilizations
from data.UserProfile import UserProfile
from components.navbar import navbar


if not st.session_state.get("logged_in", False):

    st.switch_page("pages/LoginPage.py")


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




current_specialization = None

if profile and profile.specialization_id:

    current_specialization = next(
        (
            name
            for name, specialization_id
            in specialization_options.items()
            if specialization_id == profile.specialization_id
        ),
        None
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

    specialization_name = st.selectbox(
        "Specialization",
        options=list(specialization_options.keys()),
        index=(
            list(specialization_options.keys()).index(
                current_specialization
            )
            if current_specialization
            else None
        ),
        placeholder="Select your specialization"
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

    elif not specialization_name:

        st.error("Please select your specialization.")

    else:

        specialization_id = specialization_options[
            specialization_name
        ]

        db = SessionLocal()

        try:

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



            if profile:

                profile.name = name

                profile.birthday = birthday

                profile.specialization_id = (
                    specialization_id
                )

                profile.address = address

                profile.profile_photo = photo_path




            else:

                profile = UserProfile(

                    user_id=user_id,

                    name=name,

                    birthday=birthday,

                    specialization_id=specialization_id,

                    address=address,

                    profile_photo=photo_path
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