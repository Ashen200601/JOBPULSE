import streamlit as st

from sqlalchemy import func
from sqlalchemy.orm import joinedload

from database.connection import SessionLocal
from data.User import User
from data.Role import Role
from data.UserProfile import UserProfile
from data.Specilizations import Specilizations
from data.Post import Post
from data.Gig import Gig
from data.GigOrder import GigOrder
from data.CVRequest import CVRequest
from data.data import competition_ranking
from components.navbar import navbar


if not st.session_state.get("logged_in", False):

    st.switch_page("pages/LoginPage.py")


viewer_id = st.session_state["user_id"]

is_employer = st.session_state.get("user_role") == "employer"


navbar()

st.title("Leaderboard")


board = st.selectbox(
    "Show",
    options=["Employees", "Freelancers"]
)

is_freelancer_board = board == "Freelancers"


if is_freelancer_board:

    st.write(
        "Freelancers on JOB PULSE, ranked by points earned from gig tasks."
    )

else:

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


role_name = "freelancer" if is_freelancer_board else "employee"

score_column = (
    User.freelancer_points
    if is_freelancer_board
    else User.points
)


db = SessionLocal()

try:

    query = db.query(User).join(
        Role,
        User.role_id == Role.id
    ).options(
        joinedload(User.profile).joinedload(UserProfile.specializations)
    ).filter(
        Role.name == role_name,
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

    people = query.order_by(
        func.coalesce(score_column, 0).desc()
    ).all()

    # rank across everyone with this role, using their own score column
    ranking_rows = db.query(
        User.id,
        func.coalesce(score_column, 0)
    ).join(
        Role,
        User.role_id == Role.id
    ).filter(
        Role.name == role_name
    ).order_by(
        func.coalesce(score_column, 0).desc()
    ).all()

    if is_freelancer_board:

        activity_counts = dict(
            db.query(
                GigOrder.freelancer_id,
                func.count(GigOrder.id)
            ).filter(
                GigOrder.status == "completed"
            ).group_by(
                GigOrder.freelancer_id
            ).all()
        )

    else:

        activity_counts = dict(
            db.query(
                Post.user_id,
                func.count(Post.id)
            ).group_by(
                Post.user_id
            ).all()
        )

    my_requested_ids = set()

    if is_employer and not is_freelancer_board:

        my_requested_ids = {
            request.employee_id
            for request in db.query(CVRequest).filter(
                CVRequest.employer_id == viewer_id
            ).all()
        }

finally:

    db.close()


rank_by_user = competition_ranking(ranking_rows)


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


@st.dialog("Freelancer Details", width="large")
def show_freelancer(freelancer_id):

    db = SessionLocal()

    try:

        freelancer = db.query(User).options(
            joinedload(User.profile).joinedload(UserProfile.specializations)
        ).filter(
            User.id == freelancer_id
        ).first()

        active_gigs = db.query(Gig).filter(
            Gig.user_id == freelancer_id,
            Gig.status == 1
        ).order_by(
            Gig.created_at.desc()
        ).all()

        completed_tasks = db.query(GigOrder).filter(
            GigOrder.freelancer_id == freelancer_id,
            GigOrder.status == "completed"
        ).count()

    finally:

        db.close()

    if not freelancer or not freelancer.profile:

        st.write(
            "This freelancer has not completed their profile."
        )

        return

    profile = freelancer.profile

    if profile.profile_photo:

        st.image(
            profile.profile_photo,
            width=150
        )

    st.header(profile.name or freelancer.email)

    st.write(
        f"🏆 {freelancer.freelancer_points or 0} points · "
        f"Rank #{rank_by_user.get(freelancer.id, '-')} · "
        f"{completed_tasks} completed "
        f"{'task' if completed_tasks == 1 else 'tasks'}"
    )

    if profile.specializations:

        st.write(
            "**Specializations:** "
            + ", ".join(
                specialization.name
                for specialization in profile.specializations
            )
        )

    st.write(f"**Email:** {freelancer.email}")

    st.divider()

    st.subheader("Active gigs")

    if not active_gigs:

        st.caption("No active gigs.")

    for gig in active_gigs:

        with st.container(border=True):

            st.markdown(f"**{gig.title}**")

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


if not people:

    st.info(f"No {role_name}s match your search.")

else:

    for person in people:

        profile = person.profile

        score = (
            person.freelancer_points
            if is_freelancer_board
            else person.points
        ) or 0

        with st.container(border=True):

            col1, col2, col3 = st.columns([1, 4, 2])

            with col1:

                st.subheader(
                    f"#{rank_by_user.get(person.id, '-')}"
                )

            with col2:

                st.write(f"**{profile.name or person.email}**")

                if profile.specializations:

                    st.caption(
                        ", ".join(
                            specialization.name
                            for specialization in profile.specializations
                        )
                    )

                if is_freelancer_board:

                    done = activity_counts.get(person.id, 0)

                    st.caption(
                        f"{done} completed "
                        f"{'task' if done == 1 else 'tasks'}"
                    )

                else:

                    st.caption(
                        f"{activity_counts.get(person.id, 0)} posts"
                    )

            with col3:

                st.write(f"🏆 {score}")

                if is_freelancer_board:

                    if st.button(
                        "View details",
                        key=f"view_{person.id}"
                    ):

                        show_freelancer(person.id)

                else:

                    label = (
                        "Requested"
                        if person.id in my_requested_ids
                        else "View details"
                    )

                    if st.button(
                        label,
                        key=f"view_{person.id}"
                    ):

                        show_employee(person.id)
