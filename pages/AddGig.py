from datetime import datetime

import streamlit as st
import os

from database.connection import SessionLocal
from sqlalchemy.orm import joinedload
from data.UserProfile import UserProfile
from data.Specilizations import Specilizations
from data.Gig import Gig
from data.data import GIG_CATEGORIES
from components.navbar import navbar


if not st.session_state.get("logged_in", False):

    st.switch_page("pages/LoginPage.py")


if st.session_state.get("user_role") != "freelancer":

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


st.title("Create a Gig")

st.write(
    "Offer a service to the JOB PULSE community. "
    "Gigs are separate from the points and ranking system."
)


if not profile:

    st.warning(
        "Set up your profile before creating a gig."
    )

    if st.button("Go to Profile"):

        st.switch_page("pages/SetupAcoount.py")

else:

    with st.form("create_gig"):

        title = st.text_input(
            "Gig Title",
            placeholder="I will design a modern logo for your brand"
        )

        description = st.text_area(
            "Description",
            placeholder="Describe what you offer, what's included, and how you work..."
        )

        category = st.selectbox(
            "Category",
            options=GIG_CATEGORIES,
            index=None,
            placeholder="Select a category"
        )

        specialization_names = st.multiselect(
            "Related Specializations (optional)",
            options=list(specialization_options.keys()),
            placeholder="Select one or more specializations"
        )

        col1, col2 = st.columns(2)

        with col1:

            price = st.text_input(
                "Price / Payment",
                placeholder="e.g. 5,000 or from 3,000 / project"
            )

        with col2:

            delivery_time = st.text_input(
                "Delivery Time (optional)",
                placeholder="e.g. 3 days"
            )

        gig_image = st.file_uploader(
            "Cover Image",
            type=["jpg", "jpeg", "png"]
        )

        submit = st.form_submit_button(
            "Publish Gig"
        )


    if submit:

        if not title.strip():

            st.error("Please enter a gig title.")

        elif not description.strip():

            st.error("Please enter a description.")

        elif not category:

            st.error("Please select a category.")

        elif not price.strip():

            st.error("Please enter a price / payment.")

        else:

            db = SessionLocal()

            try:

                image_path = None

                if gig_image:

                    upload_dir = "uploads/gigs"

                    os.makedirs(
                        upload_dir,
                        exist_ok=True
                    )

                    file_name = (
                        f"{user_id}_"
                        f"{gig_image.name}"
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
                            gig_image.getbuffer()
                        )

                selected_ids = [
                    specialization_options[name]
                    for name in specialization_names
                ]

                gig = Gig(
                    user_id=user_id,
                    title=title.strip(),
                    description=description,
                    price=price.strip(),
                    delivery_time=delivery_time.strip() or None,
                    category=category,
                    image_path=image_path,
                    status=1,
                    created_at=datetime.now()
                )

                if selected_ids:

                    gig.specializations = db.query(
                        Specilizations
                    ).filter(
                        Specilizations.id.in_(selected_ids)
                    ).all()

                db.add(gig)

                db.commit()

                st.success(
                    "Gig published successfully"
                )

                st.switch_page("pages/Account.py")

            except Exception as e:

                db.rollback()

                st.error(
                    f"Error creating gig: {e}"
                )

            finally:

                db.close()
