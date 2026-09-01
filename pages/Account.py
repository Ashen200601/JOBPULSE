import streamlit as st

from database.connection import SessionLocal
from sqlalchemy.orm import joinedload

from data.UserProfile import UserProfile
from data.Post import Post
from components.navbar import navbar





if not st.session_state.get("logged_in", False):

    st.switch_page("pages/LoginPage.py")


user_id = st.session_state["user_id"]


navbar()

db = SessionLocal()

try:

    profile = db.query(UserProfile).options(
        joinedload(UserProfile.specializations)
    ).filter(
        UserProfile.user_id == user_id
    ).first()

    posts = db.query(Post).filter(
        Post.user_id == user_id
    ).order_by(
        Post.created_at.desc()
    ).all()

finally:

    db.close()




st.title("My Account")

st.write(
    "View and manage your JOB PULSE profile."
)


if not profile:

    st.warning(
        "You haven't completed your profile yet."
    )

    if st.button("Setup My Account"):

        st.switch_page(
            "pages/SetupAcoount.py"
        )

else:


    if profile.profile_photo:

        st.image(
            profile.profile_photo,
            width=180
        )

    else:

        st.info(
            "No profile photo uploaded."
        )




    st.header(profile.name)


    st.subheader("Personal Information")

    col1, col2 = st.columns(2)

    with col1:

        st.write("Birthday")

        st.write(
            profile.birthday.strftime(
                "%B %d, %Y"
            )
            if profile.birthday
            else "Not provided"
        )


    with col2:

        st.write("Specializations")

        if profile.specializations:

            st.write(
                ", ".join(
                    specialization.name
                    for specialization in profile.specializations
                )
            )

        else:

            st.write("Not provided")



    st.subheader("Address")

    st.write(
        profile.address
        if profile.address
        else "Not provided"
    )



    st.divider()

    if st.button("Edit Profile"):

        st.switch_page(
            "pages/SetupAcoount.py"
        )




    st.divider()

    st.subheader("My Posts")


    if st.button("➕ Create Post"):

        st.switch_page(
            "pages/AddPost.py"
        )




    if not posts:

        st.info(
            "You haven't created any posts yet."
        )

    else:

        for post in posts:

            with st.container(border=True):

               

                st.caption(
                    post.created_at.strftime(
                        "%B %d, %Y at %I:%M %p"
                    )
                )


               

                if post.content:

                    st.write(
                        post.content
                    )


           

                if post.image_path:

                    st.image(
                        post.image_path,
                        use_container_width=True
                    )