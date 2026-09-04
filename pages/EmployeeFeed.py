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


st.title("Employee Feed")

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

        user = post.user

        profile = user.profile

        author = (
            (profile.name or profile.company_name)
            if profile and (profile.name or profile.company_name)
            else user.email
        )

        author = author.replace("*", "").replace("_", "").strip()

        specialization_text = (
            ", ".join(
                specialization.name
                for specialization in profile.specializations
            )
            if profile and profile.specializations
            else None
        )


        with st.container(border=True):

            avatar_col, meta_col = st.columns(
                [1, 9],
                vertical_alignment="center"
            )

            with avatar_col:

                if profile and profile.profile_photo:

                    st.image(
                        profile.profile_photo,
                        width=44
                    )

                else:

                    st.markdown("### 👤")

            with meta_col:

                st.markdown(f"**{author}**")

                line = post.created_at.strftime(
                    "%b %d, %Y · %I:%M %p"
                )

                if specialization_text:

                    line = f"{specialization_text}  ·  {line}"

                st.caption(line)


            if post.category:

                st.caption(f"🏷️ {post.category}")

            st.write(post.content)

            if post.image_path:

                st.image(
                    post.image_path,
                    width=400
                )


            like_col, comment_col, _ = st.columns([1, 1.2, 5])

            with like_col:

                st.button(
                    "👍 Like",
                    key=f"like_{post.id}"
                )

            with comment_col:

                st.button(
                    "💬 Comment",
                    key=f"comment_{post.id}"
                )
