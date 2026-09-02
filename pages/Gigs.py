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
            width=420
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

        st.caption(" · ".join(meta))

    if gig.specializations:

        st.caption(
            "🏷️ "
            + ", ".join(
                specialization.name
                for specialization in gig.specializations
            )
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

                if profile and profile.profile_photo:

                    st.image(
                        profile.profile_photo,
                        width=48
                    )

                else:

                    st.markdown("### 👤")

            with info_col:

                st.markdown(f"**{gig.title}**")

                st.caption(
                    f"by {gig_author(gig)}  ·  "
                    f"{gig.created_at.strftime('%b %d, %Y')}"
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

                st.caption(" · ".join(meta))

            if gig.image_path:

                st.image(
                    gig.image_path,
                    width=320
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
