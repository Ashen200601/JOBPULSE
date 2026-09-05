import base64
import os
from datetime import datetime

import streamlit as st

from database.connection import SessionLocal
from sqlalchemy.orm import joinedload
from data.Gig import Gig
from data.GigOrder import GigOrder
from data.User import User
from data.UserProfile import UserProfile
from data.data import GIG_CATEGORIES
from components.navbar import navbar


if not st.session_state.get("logged_in", False):

    st.switch_page("pages/LoginPage.py")


viewer_id = st.session_state["user_id"]

viewer_role = st.session_state.get("user_role")

can_give_task = viewer_role in ("employee", "employer")

navbar()

st.title("Gigs")

st.write(
    "Browse services offered by freelancers on JOB PULSE."
)


search_col, category_col = st.columns([2, 1])

with search_col:

    keyword = st.text_input(
        "Search gigs",
        placeholder="Search by title or freelancer name"
    )

with category_col:

    category_filter = st.selectbox(
        "Category",
        options=["All categories"] + GIG_CATEGORIES
    )


db = SessionLocal()

try:

    query = db.query(Gig).options(
        joinedload(Gig.user).joinedload(User.profile),
        joinedload(Gig.specializations)
    ).filter(
        Gig.status == 1
    )

    if category_filter != "All categories":

        query = query.filter(Gig.category == category_filter)

    gigs = query.order_by(
        Gig.created_at.desc()
    ).all()

finally:

    db.close()


def gig_author(gig):

    profile = gig.user.profile if gig.user else None

    name = (
        (profile.name or profile.company_name)
        if profile and (profile.name or profile.company_name)
        else gig.user.email
        if gig.user
        else "A freelancer"
    )

    return name.replace("*", "").replace("_", "").strip()


def render_gig_avatar(name, photo_path):

    if photo_path and os.path.exists(photo_path):

        with open(photo_path, "rb") as f:
            photo_b64 = base64.b64encode(f.read()).decode()

        photo_ext = (
            os.path.splitext(photo_path)[1].lstrip(".")
            or "jpeg"
        )

        st.markdown(
            f"""
            <div class="gig-avatar"
                 style="background-image:url('data:image/{photo_ext};base64,{photo_b64}')">
            </div>
            """,
            unsafe_allow_html=True
        )

    else:

        initial = name[:1].upper() if name else "?"

        st.markdown(
            f'<div class="gig-avatar gig-avatar-fallback">{initial}</div>',
            unsafe_allow_html=True
        )


st.markdown(
    """
    <style>
        .gig-avatar {
            width: 48px;
            height: 48px;
            border-radius: 50%;
            background-size: cover;
            background-position: center;
            flex-shrink: 0;
        }

        .gig-avatar-fallback {
            display: flex;
            align-items: center;
            justify-content: center;
            background: linear-gradient(135deg, #3B82F6, #2563EB);
            color: #FFFFFF;
            font-weight: 700;
            font-size: 1.1rem;
        }

        .gig-title {
            font-size: 1.05rem;
            font-weight: 700;
            color: #F3F7FC;
        }

        .gig-meta {
            font-size: 0.8rem;
            color: #7C8BA1;
            margin-top: 0.1rem;
        }

        .gig-badge-row {
            display: flex;
            flex-wrap: wrap;
            gap: 0.4rem;
            margin: 0.7rem 0 0.9rem;
        }

        .gig-badge {
            display: inline-block;
            padding: 0.2rem 0.65rem;
            border-radius: 999px;
            background: rgba(120, 160, 220, 0.12);
            border: 1px solid rgba(120, 160, 220, 0.22);
            color: #A9B7CC;
            font-size: 0.75rem;
            font-weight: 500;
        }

        .gig-badge.is-tag {
            background: rgba(59, 130, 246, 0.12);
            border-color: rgba(59, 130, 246, 0.22);
            color: #93C5FD;
        }

        [data-testid="stImage"] img {
            border-radius: 14px;
        }
    </style>
    """,
    unsafe_allow_html=True
)


if keyword and keyword.strip():

    needle = keyword.strip().lower()

    gigs = [
        gig
        for gig in gigs
        if needle in gig.title.lower()
        or needle in gig_author(gig).lower()
    ]


@st.dialog("Gig details", width="large")
def show_gig(gig_id):

    db = SessionLocal()

    try:

        gig = db.query(Gig).options(
            joinedload(Gig.user).joinedload(User.profile),
            joinedload(Gig.specializations)
        ).filter(
            Gig.id == gig_id
        ).first()

    finally:

        db.close()

    if not gig:

        st.warning("This gig is no longer available.")

        return

    st.markdown(f"### {gig.title}")

    st.caption(
        f"by {gig_author(gig)}  ·  "
        f"{gig.created_at.strftime('%b %d, %Y')}"
    )

    if gig.image_path:

        st.image(
            gig.image_path,
            width=480
        )

    meta = [
        value
        for value in [
            gig.category,
            f"💰 {gig.price}" if gig.price else None,
            f"⏱️ {gig.delivery_time}" if gig.delivery_time else None
        ]
        if value
    ]

    tags = [
        specialization.name
        for specialization in gig.specializations
    ]

    if meta or tags:

        badges_html = "".join(
            f'<span class="gig-badge">{value}</span>'
            for value in meta
        ) + "".join(
            f'<span class="gig-badge is-tag">🏷️ {tag}</span>'
            for tag in tags
        )

        st.markdown(
            f'<div class="gig-badge-row">{badges_html}</div>',
            unsafe_allow_html=True
        )

    st.write(gig.description)

    author_email = gig.user.email if gig.user else None

    if author_email:

        st.info(
            f"Interested? Contact the freelancer at {author_email}"
        )

    if not can_give_task or gig.user_id == viewer_id:

        return

    st.divider()

    st.markdown("**Give this freelancer a task**")

    check_db = SessionLocal()

    try:

        existing = check_db.query(GigOrder).filter(
            GigOrder.gig_id == gig.id,
            GigOrder.client_id == viewer_id,
            GigOrder.status.notin_(["completed", "declined"])
        ).first()

    finally:

        check_db.close()

    if existing:

        st.success(
            "You already have an open task for this gig. "
            "Track it on the Tasks page."
        )

        return

    with st.form(f"give_task_{gig.id}"):

        task_description = st.text_area(
            "Task Description",
            placeholder="Describe exactly what you need done..."
        )

        contact_no = st.text_input(
            "Contact Number",
            placeholder="e.g. 07X XXX XXXX"
        )

        notes = st.text_area(
            "Other Details (optional)",
            placeholder="Budget, deadline expectations, references..."
        )

        send_task = st.form_submit_button("Send Task")

    if send_task:

        if not task_description.strip():

            st.error("Please describe the task.")

        elif not contact_no.strip():

            st.error("Please add a contact number.")

        else:

            db = SessionLocal()

            try:

                db.add(
                    GigOrder(
                        gig_id=gig.id,
                        client_id=viewer_id,
                        freelancer_id=gig.user_id,
                        description=task_description.strip(),
                        contact_no=contact_no.strip(),
                        notes=notes.strip() or None,
                        status="pending",
                        created_at=datetime.now()
                    )
                )

                db.commit()

                st.success(
                    "Task sent to the freelancer. "
                    "Track it on the Tasks page."
                )

                st.rerun()

            except Exception as e:

                db.rollback()

                st.error(f"Could not send the task: {e}")

            finally:

                db.close()


if not gigs:

    st.info(
        "No gigs match your search yet."
    )

else:

    for gig in gigs:

        profile = gig.user.profile if gig.user else None

        with st.container(border=True):

            avatar_col, info_col = st.columns(
                [1, 8],
                vertical_alignment="center"
            )

            with avatar_col:

                render_gig_avatar(
                    gig_author(gig),
                    profile.profile_photo if profile else None
                )

            with info_col:

                st.markdown(
                    f"""
                    <div class="gig-title">{gig.title}</div>
                    <div class="gig-meta">by {gig_author(gig)}  ·
                        {gig.created_at.strftime('%b %d, %Y')}</div>
                    """,
                    unsafe_allow_html=True
                )

            meta = [
                value
                for value in [
                    gig.category,
                    f"💰 {gig.price}" if gig.price else None,
                    f"⏱️ {gig.delivery_time}" if gig.delivery_time else None
                ]
                if value
            ]

            if meta:

                badges_html = "".join(
                    f'<span class="gig-badge">{value}</span>'
                    for value in meta
                )

                st.markdown(
                    f'<div class="gig-badge-row">{badges_html}</div>',
                    unsafe_allow_html=True
                )

            if gig.image_path:

                st.image(
                    gig.image_path,
                    width=400
                )

            preview = gig.description.strip().replace("\n", " ")

            if len(preview) > 180:

                preview = preview[:180] + "…"

            st.write(preview)

            if st.button(
                "View gig",
                key=f"view_gig_{gig.id}"
            ):

                show_gig(gig.id)
