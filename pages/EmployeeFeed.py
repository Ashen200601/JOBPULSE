import streamlit as st



from database.connection import SessionLocal
from sqlalchemy.orm import joinedload
from components.navbar import navbar

from data.Post import Post
from data.User import User
from data.UserProfile import UserProfile




if not st.session_state.get("logged_in", False):

    st.switch_page(
        "pages/LoginPage.py"
    )


current_user_id = st.session_state["user_id"]

navbar()


st.title(" Employee Feed")

st.write(
    "See what other employees are sharing on JOB PULSE."
)




db = SessionLocal()

try:

    posts = db.query(Post).options(
        joinedload(Post.user)
            .joinedload(User.profile)
            .joinedload(UserProfile.specializations)
    ).filter(
        Post.user_id != current_user_id
    ).order_by(
        Post.created_at.desc()
    ).all()

finally:

    db.close()



if not posts:

    st.info(
        "There are no posts from other employees yet."
    )

else:

    for post in posts:

        with st.container(border=True):



            user = post.user

            profile = user.profile


            col1, col2 = st.columns(
                [1, 5]
            )


            with col1:

                if profile and profile.profile_photo:

                    st.image(
                        profile.profile_photo,
                        width=70
                    )

                else:

                    st.write("👤")


            with col2:

                if profile:

                    st.subheader(
                        profile.name
                    )

                    if profile.specializations:

                        st.caption(
                            ", ".join(
                                specialization.name
                                for specialization in profile.specializations
                            )
                        )

                else:

                    st.subheader(
                        user.email
                    )




            st.caption(
                post.created_at.strftime(
                    "%B %d, %Y at %I:%M %p"
                )
            )




            st.write(
                post.content
            )




            if post.image_path:

                st.image(
                    post.image_path,
                    use_container_width=True
                )



            col1, col2 = st.columns(2)

            with col1:

                st.button(
                    "Like",
                    key=f"like_{post.id}"
                )

            with col2:

                st.button(
                    "Comment",
                    key=f"comment_{post.id}"
                )