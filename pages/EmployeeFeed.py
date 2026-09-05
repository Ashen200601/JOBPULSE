import base64
import os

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

user_role = st.session_state.get("user_role")

navbar()


db = SessionLocal()

try:

    current_user = db.query(User).options(
        joinedload(User.profile)
            .joinedload(UserProfile.specializations)
    ).filter(
        User.id == current_user_id
    ).first()

finally:

    db.close()


my_specialization_ids = (
    {
        specialization.id
        for specialization in current_user.profile.specializations
    }
    if current_user and current_user.profile
    else set()
)


with st.container(key="feed_content"):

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


    prioritize_my_specialization = st.checkbox(
        "Prioritize my specialization",
        disabled=not my_specialization_ids,
        help=(
            "Show posts matching your specializations first."
            if my_specialization_ids
            else "Add a specialization to your profile to use this."
        )
    )

    if prioritize_my_specialization and my_specialization_ids:

        posts = sorted(
            posts,
            key=lambda post: post.specialization_id not in my_specialization_ids
        )


    if not posts:

        st.info(
            "There are no posts from other employees yet."
        )

    else:

        st.markdown(
            """
            <style>
                .st-key-feed_content div[data-testid="stVerticalBlockBorderWrapper"] {
                    padding: 4px 0;
                }

                .post-header {
                    display: flex;
                    align-items: center;
                    gap: 0.7rem;
                }

                .post-avatar {
                    flex-shrink: 0;
                    width: 44px;
                    height: 44px;
                    border-radius: 50%;
                    background-size: cover;
                    background-position: center;
                }

                .post-avatar-fallback {
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    background: linear-gradient(135deg, #3B82F6, #2563EB);
                    color: #FFFFFF;
                    font-weight: 700;
                    font-size: 1rem;
                }

                .post-author {
                    font-weight: 700;
                    color: #F3F7FC;
                    font-size: 0.95rem;
                }

                .post-meta {
                    font-size: 0.78rem;
                    color: #7C8BA1;
                    margin-top: 0.1rem;
                }

                .post-category {
                    display: inline-block;
                    margin-top: 0.6rem;
                    padding: 0.2rem 0.65rem;
                    border-radius: 999px;
                    background: rgba(59, 130, 246, 0.12);
                    color: #93C5FD;
                    font-size: 0.72rem;
                    font-weight: 600;
                    letter-spacing: 0.2px;
                }

                .st-key-feed_content [data-testid="stImage"] img {
                    border-radius: 12px;
                    max-height: 380px;
                    width: 100%;
                    object-fit: cover;
                }

                .st-key-feed_content [data-testid="stColumn"] .stButton > button {
                    background: transparent;
                    color: #A9B7CC;
                    border: 1px solid rgba(120, 160, 220, 0.22);
                    box-shadow: none;
                    font-size: 0.82rem;
                    font-weight: 500;
                    padding: 0.3rem 0.8rem;
                }

                .st-key-feed_content [data-testid="stColumn"] .stButton > button:hover {
                    background: rgba(59, 130, 246, 0.10);
                    color: #DCE7F5;
                    border-color: rgba(120, 160, 220, 0.35);
                    filter: none;
                    box-shadow: none;
                }
            </style>
            """,
            unsafe_allow_html=True
        )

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

            if profile and profile.profile_photo and os.path.exists(profile.profile_photo):

                with open(profile.profile_photo, "rb") as f:
                    avatar_b64 = base64.b64encode(f.read()).decode()

                avatar_ext = (
                    os.path.splitext(profile.profile_photo)[1].lstrip(".")
                    or "jpeg"
                )

                avatar_html = (
                    f'<div class="post-avatar" '
                    f'style="background-image:url(\'data:image/{avatar_ext};base64,{avatar_b64}\')">'
                    f'</div>'
                )

            else:

                initial = author[:1].upper() if author else "?"

                avatar_html = (
                    f'<div class="post-avatar post-avatar-fallback">{initial}</div>'
                )

            meta_line = post.created_at.strftime("%b %d, %Y · %I:%M %p")

            if specialization_text:

                meta_line = f"{specialization_text} · {meta_line}"


            with st.container(border=True):

                st.markdown(
                    f"""
                    <div class="post-header">
                        {avatar_html}
                        <div>
                            <div class="post-author">{author}</div>
                            <div class="post-meta">{meta_line}</div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

                if post.category:

                    st.markdown(
                        f'<div class="post-category">🏷️ {post.category}</div>',
                        unsafe_allow_html=True
                    )

                st.write(post.content)

                if post.image_path:

                    st.image(
                        post.image_path,
                        use_container_width=True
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
