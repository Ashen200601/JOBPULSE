import streamlit as st

from sqlalchemy import func
from sqlalchemy.orm import joinedload

from database.connection import SessionLocal
from data.User import User
from data.Role import Role
from data.UserProfile import UserProfile
from data.Specilizations import Specilizations
from data.Post import Post
from data.CVRequest import CVRequest
from components.navbar import navbar


if not st.session_state.get("logged_in", False):

    st.switch_page("pages/LoginPage.py")


viewer_id = st.session_state["user_id"]

is_employer = st.session_state.get("user_role") == "employer"


navbar()

st.title("Leaderboard")

st.write(
    "Employees on JOB PULSE, ranked by points earned from posts."
)


db = SessionLocal()

try:

    all_specializations = db.query(
        Specilizations
    ).filter_by(
        status=2
    ).all()

finally:

    db.close()


specialization_options = {
    specialization.name: specialization.id
    for specialization in all_specializations
}


col1, col2 = st.columns(2)

with col1:

    name_term = st.text_input(
        "Search by name"
    )

with col2:

    specialization_name = st.selectbox(
        "Filter by specialization",
        options=["All"] + list(specialization_options.keys())
    )


db = SessionLocal()

try:

    query = db.query(User).join(
        Role,
        User.role_id == Role.id
    ).options(
        joinedload(User.profile).joinedload(UserProfile.specializations)
    ).filter(
        Role.name == "employee",
        User.profile.has()
    )

    if name_term.strip():

        query = query.filter(
            User.profile.has(
                UserProfile.name.ilike(f"%{name_term.strip()}%")
            )
        )

    if specialization_name != "All":

        spec_id = specialization_options[specialization_name]

        query = query.filter(
            User.profile.has(
                UserProfile.specializations.any(
                    Specilizations.id == spec_id
                )
            )
        )

    employees = query.order_by(
        func.coalesce(User.points, 0).desc()
    ).all()

    # global rank — across every user, so it matches the rank shown
    # on each user's account page
    ranking_rows = db.query(
        User.id,
        func.coalesce(User.points, 0)
    ).order_by(
        func.coalesce(User.points, 0).desc()
    ).all()

    post_counts = dict(
        db.query(
            Post.user_id,
            func.count(Post.id)
        ).group_by(
            Post.user_id
        ).all()
    )

    my_requested_ids = set()

    if is_employer:

        my_requested_ids = {
            request.employee_id
            for request in db.query(CVRequest).filter(
                CVRequest.employer_id == viewer_id
            ).all()
        }

finally:

    db.close()


# competition ranking — employees with the same points share a rank
rank_by_user = {}

previous_points = None

current_rank = 0

for position, (employee_id, points) in enumerate(ranking_rows, start=1):

    if points != previous_points:

        current_rank = position

        previous_points = points

    rank_by_user[employee_id] = current_rank


@st.dialog("Employee Details", width="large")
def show_employee(employee_id):

    db = SessionLocal()

    try:

        employee = db.query(User).options(
            joinedload(User.profile).joinedload(UserProfile.specializations)
        ).filter(
            User.id == employee_id
        ).first()

        already_requested = is_employer and (
            db.query(CVRequest).filter(
                CVRequest.employer_id == viewer_id,
                CVRequest.employee_id == employee_id
            ).first()
            is not None
        )

    finally:

        db.close()

    if not employee or not employee.profile:

        st.write(
            "This employee has not completed their profile."
        )

        return

    profile = employee.profile

    if profile.profile_photo:

        st.image(
            profile.profile_photo,
            width=150
        )

    st.header(profile.name or employee.email)

    st.write(
        f"🏆 {employee.points or 0} points · "
        f"Rank #{rank_by_user.get(employee.id, '-')}"
    )

    if profile.birthday:

        st.write(
            f"**Birthday:** "
            f"{profile.birthday.strftime('%B %d, %Y')}"
        )

    if profile.specializations:

        st.write(
            "**Specializations:** "
            + ", ".join(
                specialization.name
                for specialization in profile.specializations
            )
        )

    if profile.address:

        st.write(f"**Address:** {profile.address}")

    st.write(f"**Email:** {employee.email}")


    if is_employer:

        st.divider()

        if already_requested:

            st.success("You have already requested this CV.")

        else:

            message = st.text_area(
                "Message (optional)",
                placeholder="Tell them why you'd like their CV..."
            )

            if st.button("Request CV"):

                db = SessionLocal()

                try:

                    db.add(
                        CVRequest(
                            employer_id=viewer_id,
                            employee_id=employee_id,
                            message=message.strip() or None
                        )
                    )

                    db.commit()

                    st.success("CV request sent!")

                    st.rerun()

                except Exception as e:

                    db.rollback()

                    st.error(
                        f"Could not send request: {e}"
                    )

                finally:

                    db.close()


if not employees:

    st.info("No employees match your search.")

else:

    for employee in employees:

        profile = employee.profile

        with st.container(border=True):

            col1, col2, col3 = st.columns([1, 4, 2])

            with col1:

                st.subheader(
                    f"#{rank_by_user.get(employee.id, '-')}"
                )

            with col2:

                st.write(f"**{profile.name or employee.email}**")

                if profile.specializations:

                    st.caption(
                        ", ".join(
                            specialization.name
                            for specialization in profile.specializations
                        )
                    )

                st.caption(
                    f"{post_counts.get(employee.id, 0)} posts"
                )

            with col3:

                st.write(f"🏆 {employee.points or 0}")

                label = (
                    "Requested"
                    if employee.id in my_requested_ids
                    else "View details"
                )

                if st.button(
                    label,
                    key=f"view_{employee.id}"
                ):

                    show_employee(employee.id)
