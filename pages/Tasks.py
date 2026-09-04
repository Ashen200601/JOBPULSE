from datetime import date

import streamlit as st

from database.connection import SessionLocal
from sqlalchemy.orm import joinedload
from data.GigOrder import GigOrder
from data.Gig import Gig
from data.User import User
from data.UserProfile import UserProfile
from data.data import (
    GIG_ORDER_STATUS_LABELS,
    GIG_ACCEPTED_STATUSES,
    calculate_freelancer_points
)
from components.navbar import navbar


if not st.session_state.get("logged_in", False):

    st.switch_page("pages/LoginPage.py")


user_id = st.session_state["user_id"]

user_role = st.session_state.get("user_role")

is_freelancer = user_role == "freelancer"

navbar()


def party_name(user):

    profile = user.profile if user else None

    name = (
        (profile.name or profile.company_name)
        if profile and (profile.name or profile.company_name)
        else user.email
        if user
        else "Someone"
    )

    return name.replace("*", "").replace("_", "").strip()


def recompute_freelancer_points(db, freelancer_id):

    accepted = db.query(GigOrder).filter(
        GigOrder.freelancer_id == freelancer_id,
        GigOrder.status.in_(GIG_ACCEPTED_STATUSES)
    ).count()

    completed = db.query(GigOrder).filter(
        GigOrder.freelancer_id == freelancer_id,
        GigOrder.status == "completed"
    ).count()

    freelancer = db.get(User, freelancer_id)

    freelancer.freelancer_points = calculate_freelancer_points(
        accepted,
        completed
    )


def set_status(order_id, new_status, start_date=None, end_date=None):

    db = SessionLocal()

    try:

        row = db.get(GigOrder, order_id)

        row.status = new_status

        if start_date is not None:

            row.start_date = start_date

        if end_date is not None:

            row.end_date = end_date

        recompute_freelancer_points(db, row.freelancer_id)

        db.commit()

    finally:

        db.close()

    st.rerun()


db = SessionLocal()

try:

    query = db.query(GigOrder).options(
        joinedload(GigOrder.gig),
        joinedload(GigOrder.client).joinedload(User.profile),
        joinedload(GigOrder.freelancer).joinedload(User.profile)
    )

    if is_freelancer:

        orders = query.filter(
            GigOrder.freelancer_id == user_id
        ).order_by(
            GigOrder.created_at.desc()
        ).all()

    else:

        orders = query.filter(
            GigOrder.client_id == user_id
        ).order_by(
            GigOrder.created_at.desc()
        ).all()

finally:

    db.close()


if is_freelancer:

    st.title("My Jobs")

    st.write(
        "Tasks clients have sent you for your gigs. "
        "This flow is separate from points and ranking."
    )

else:

    st.title("My Tasks")

    st.write(
        "Tasks you have sent to freelancers."
    )


if not orders:

    st.info(
        "Nothing here yet."
        if is_freelancer
        else "You haven't sent any tasks yet. Browse the Gigs page."
    )


for order in orders:

    gig = order.gig

    other = order.client if is_freelancer else order.freelancer

    with st.container(border=True):

        st.markdown(
            f"**{gig.title if gig else 'Gig'}**"
        )

        st.caption(
            f"{'From' if is_freelancer else 'To'} "
            f"{party_name(other)}  ·  "
            f"{GIG_ORDER_STATUS_LABELS.get(order.status, order.status)}  ·  "
            f"{order.created_at.strftime('%b %d, %Y')}"
        )

        st.markdown("**Task**")

        st.write(order.description)

        if order.contact_no:

            st.caption(f"📞 {order.contact_no}")

        if order.notes:

            st.caption(f"📝 {order.notes}")

        if order.start_date:

            st.caption(
                f"Start date: {order.start_date.strftime('%b %d, %Y')}"
            )

        if order.end_date:

            st.caption(
                f"End date: {order.end_date.strftime('%b %d, %Y')}"
            )

        st.divider()

        # ---- freelancer actions ----
        if is_freelancer:

            if order.status == "pending":

                accept_col, decline_col = st.columns(2)

                with accept_col:

                    if st.button(
                        "Accept task",
                        key=f"accept_{order.id}"
                    ):

                        set_status(order.id, "accepted")

                with decline_col:

                    if st.button(
                        "Decline",
                        key=f"decline_{order.id}"
                    ):

                        set_status(order.id, "declined")

            elif order.status == "accepted":

                start_value = st.date_input(
                    "Start date",
                    value=date.today(),
                    key=f"start_{order.id}"
                )

                if st.button(
                    "Set start date",
                    key=f"set_start_{order.id}"
                ):

                    set_status(
                        order.id,
                        "started",
                        start_date=start_value
                    )

            elif order.status == "started":

                end_value = st.date_input(
                    "End date",
                    value=order.start_date or date.today(),
                    min_value=order.start_date or None,
                    key=f"end_{order.id}"
                )

                if st.button(
                    "Set end date",
                    key=f"set_end_{order.id}"
                ):

                    set_status(
                        order.id,
                        "delivered",
                        end_date=end_value
                    )

            elif order.status == "delivered":

                st.info(
                    "Waiting for the client to confirm completion."
                )

            elif order.status == "completed":

                st.success("This job is completed.")

            elif order.status == "declined":

                st.caption("You declined this task.")

        # ---- client (job giver) actions ----
        else:

            if order.status == "pending":

                st.info(
                    "Waiting for the freelancer to accept."
                )

            elif order.status == "accepted":

                st.info(
                    "Accepted. Waiting for the freelancer to start."
                )

            elif order.status == "started":

                st.info(
                    "In progress. The freelancer has started the work."
                )

            elif order.status == "delivered":

                st.write(
                    "The freelancer has marked this task delivered."
                )

                if st.button(
                    "Accept end / Confirm completion",
                    key=f"confirm_{order.id}"
                ):

                    set_status(order.id, "completed")

            elif order.status == "completed":

                st.success("You confirmed this task as completed.")

            elif order.status == "declined":

                st.caption("The freelancer declined this task.")
