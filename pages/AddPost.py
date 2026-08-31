from datetime import datetime

import streamlit as st
import os

from database.connection import SessionLocal
from data.Post import Post
from components.navbar import navbar



if not st.session_state.get("logged_in", False):

    st.switch_page(
        "pages/LoginPage.py"
    )


user_id = st.session_state["user_id"]

navbar()

st.title("Create Post")

st.write(
    "Share something with the JOB PULSE community."
)


with st.form("create_post"):

    content = st.text_area(
        "What's on your mind?",
        placeholder="Write something..."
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




            post = Post(

                user_id=user_id,

                content=content,

                image_path=image_path,

                created_at=datetime.now()
            )

            db.add(post)

            db.commit()

            st.success(
                "Post published successfully"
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