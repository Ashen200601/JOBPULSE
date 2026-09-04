from datetime import datetime

import streamlit as st
import os

from database.connection import SessionLocal
from sqlalchemy.orm import joinedload
from data.Post import Post
from data.User import User
from data.UserProfile import UserProfile
from data.Specilizations import Specilizations
from data.data import (
    calculate_post_points,
    CATEGORY_POINTS,
    FREELANCER_POST_CATEGORY
)
from components.navbar import navbar



if not st.session_state.get("logged_in", False):

    st.switch_page(
        "pages/LoginPage.py"
    )


if st.session_state.get("user_role") == "employer":

    st.switch_page("pages/Account.py")


user_id = st.session_state["user_id"]

is_freelancer = st.session_state.get("user_role") == "freelancer"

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

my_specialization_ids = (
    {
        specialization.id
        for specialization in profile.specializations
    }
    if profile
    else set()
)


st.title("Create Post")

st.write(
    "Share something with the JOB PULSE community."
)


with st.form("create_post"):

    content = st.text_area(
        "What's on your mind?",
        placeholder="Write something..."
    )

    post_specialization_name = st.selectbox(
        "Post Specialization",
        options=list(specialization_options.keys()),
        index=None,
        placeholder="Select the specialization this post is about"
    )

    if is_freelancer:

        st.caption(
            f"Freelancer posts are always in the "
            f"**{FREELANCER_POST_CATEGORY}** category."
        )

        category = FREELANCER_POST_CATEGORY

    else:

        category = st.selectbox(
            "Category",
            options=list(CATEGORY_POINTS.keys()),
            index=None,
            placeholder="Select a category"
        )

    post_image = st.file_uploader(
        "Add an image",
        type=[
            "jpg",
            "jpeg",
            "png"
        ]
    )

    submit = st.form_submit_button(
        " Publish Post"
    )




if submit:

    if not content.strip():

        st.error(
            "Please write something before posting."
        )

    elif not post_specialization_name:

        st.error(
            "Please select the post's specialization."
        )

    elif not category:

        st.error(
            "Please select a category."
        )

    else:

        db = SessionLocal()

        try:

            image_path = None



            if post_image:

                upload_dir = "uploads/posts"

                os.makedirs(
                    upload_dir,
                    exist_ok=True
                )

                extension = os.path.splitext(
                    post_image.name
                )[1]

                file_name = (
                    f"{user_id}_"
                    f"{post_image.name}"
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
                        post_image.getbuffer()
                    )



            post_specialization_id = specialization_options[
                post_specialization_name
            ]

            specialization_matches = (
                post_specialization_id in my_specialization_ids
            )

            points_earned = calculate_post_points(
                specialization_matches,
                category
            )


            post = Post(

                user_id=user_id,

                content=content,

                image_path=image_path,

                specialization_id=post_specialization_id,

                category=category,

                points_awarded=points_earned,

                created_at=datetime.now()
            )

            db.add(post)

            user = db.get(User, user_id)

            user.points = (user.points or 0) + points_earned

            db.commit()

            st.success(
                f"Post published successfully! "
                f"You earned {points_earned} points 🎉"
            )

            st.switch_page(
                "pages/Account.py"
            )

        except Exception as e:

            db.rollback()

            st.error(
                f"Error creating post: {e}"
            )

        finally:

            db.close()
