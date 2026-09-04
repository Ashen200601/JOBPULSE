import streamlit as st

from database.connection import SessionLocal
from sqlalchemy import func
from sqlalchemy.orm import joinedload

from data.User import User
from data.Role import Role
from data.UserProfile import UserProfile
from data.Post import Post
from data.Vacancy import Vacancy
from data.VacancyApplication import VacancyApplication
from data.CVRequest import CVRequest
from data.Gig import Gig
from components.navbar import navbar





if not st.session_state.get("logged_in", False):

    st.switch_page("pages/LoginPage.py")


user_id = st.session_state["user_id"]

user_role = st.session_state.get("user_role")

is_employer = user_role == "employer"

is_freelancer = user_role == "freelancer"


navbar()

db = SessionLocal()

try:

    user = db.get(User, user_id)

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

    vacancies = db.query(Vacancy).filter(
        Vacancy.user_id == user_id
    ).order_by(
        Vacancy.created_at.desc()
    ).all()

    gigs = []

    if is_freelancer:

        gigs = db.query(Gig).options(
            joinedload(Gig.specializations)
        ).filter(
            Gig.user_id == user_id
        ).order_by(
            Gig.created_at.desc()
        ).all()

    cv_requests_received = []

    cv_requests_sent = []

    my_applications = []

    applications_by_vacancy = {}

    if is_freelancer:

        # freelancers are ranked separately, by gig-task points, among
        # freelancers only
        my_points = user.freelancer_points or 0

        score_column = func.coalesce(User.freelancer_points, 0)

        rank_scope = db.query(User).join(
            Role,
            User.role_id == Role.id
        ).filter(
            Role.name == "freelancer"
        )

        ahead = rank_scope.filter(
            score_column > my_points
        ).count()

        total_users = rank_scope.count()

    else:

        # rank across every user, by post points
        my_points = user.points or 0

        ahead = db.query(
            func.count(User.id)
        ).filter(
            func.coalesce(User.points, 0) > my_points
        ).scalar()

        total_users = db.query(
            func.count(User.id)
        ).scalar()

    rank = ahead + 1

    if user_role == "employee":

        cv_requests_received = db.query(CVRequest).options(
            joinedload(CVRequest.employer).joinedload(User.profile)
        ).filter(
            CVRequest.employee_id == user_id
        ).order_by(
            CVRequest.created_at.desc()
        ).all()

        my_applications = db.query(VacancyApplication).options(
            joinedload(VacancyApplication.vacancy)
                .joinedload(Vacancy.user)
                .joinedload(User.profile)
        ).filter(
            VacancyApplication.employee_id == user_id
        ).order_by(
            VacancyApplication.created_at.desc()
        ).all()

    if is_employer:

        cv_requests_sent = db.query(CVRequest).options(
            joinedload(CVRequest.employee).joinedload(User.profile)
        ).filter(
            CVRequest.employer_id == user_id
        ).order_by(
            CVRequest.created_at.desc()
        ).all()

        vacancy_applications = db.query(VacancyApplication).options(
            joinedload(VacancyApplication.employee).joinedload(User.profile)
        ).join(
            Vacancy,
            VacancyApplication.vacancy_id == Vacancy.id
        ).filter(
            Vacancy.user_id == user_id
        ).order_by(
            VacancyApplication.created_at.desc()
        ).all()

        for application in vacancy_applications:

            applications_by_vacancy.setdefault(
                application.vacancy_id,
                []
            ).append(application)

finally:

    db.close()




st.title("My Account")

st.write(
    "View and manage your JOB PULSE profile."
)


if is_employer:

    if not profile or not profile.company_name:

        st.warning(
            "You haven't set up your company profile yet."
        )

        if st.button("Setup Company Profile"):

            st.switch_page(
                "pages/CompanyProfile.py"
            )

    else:

        if profile.profile_photo:

            st.image(
                profile.profile_photo,
                width=180
            )

        else:

            st.info(
                "No company logo uploaded."
            )


        st.header(profile.company_name)

        if profile.company_location:

            st.caption(profile.company_location)

        if profile.company_website:

            st.write(profile.company_website)


        st.subheader("About")

        st.write(
            profile.company_description
            if profile.company_description
            else "Not provided"
        )


        st.subheader("Specializations")

        if profile.specializations:

            st.write(
                ", ".join(
                    specialization.name
                    for specialization in profile.specializations
                )
            )

        else:

            st.write("Not provided")


        st.divider()

        col1, col2 = st.columns(2)

        with col1:

            if st.button("Manage Company Profile"):

                st.switch_page("pages/CompanyProfile.py")

        with col2:

            if st.button("➕ Post a Vacancy"):

                st.switch_page("pages/AddVacancy.py")


        st.divider()

        st.subheader("My Vacancies")

        if not vacancies:

            st.info(
                "You haven't posted any vacancies yet."
            )

        else:

            for vacancy in vacancies:

                with st.container(border=True):

                    st.markdown(f"**{vacancy.title}**")

                    status_label = (
                        "Active"
                        if vacancy.status == 1
                        else "Closed"
                    )

                    st.caption(
                        f"{status_label} · "
                        f"{vacancy.created_at.strftime('%B %d, %Y')}"
                    )

                    if vacancy.status == 1:

                        if st.button(
                            "Close vacancy",
                            key=f"close_{vacancy.id}"
                        ):

                            db = SessionLocal()

                            try:

                                row = db.get(
                                    Vacancy,
                                    vacancy.id
                                )

                                row.status = 0

                                db.commit()

                            finally:

                                db.close()

                            st.rerun()

                    else:

                        if st.button(
                            "Reopen vacancy",
                            key=f"reopen_{vacancy.id}"
                        ):

                            db = SessionLocal()

                            try:

                                row = db.get(
                                    Vacancy,
                                    vacancy.id
                                )

                                row.status = 1

                                db.commit()

                            finally:

                                db.close()

                            st.rerun()

                    applicants = applications_by_vacancy.get(
                        vacancy.id,
                        []
                    )

                    if not applicants:

                        st.caption("No applicants yet")

                    else:

                        with st.expander(
                            f"{len(applicants)} "
                            f"{'applicant' if len(applicants) == 1 else 'applicants'}"
                        ):

                            for applicant in applicants:

                                applicant_profile = applicant.employee.profile

                                applicant_name = (
                                    applicant_profile.name
                                    if applicant_profile
                                    and applicant_profile.name
                                    else applicant.employee.email
                                )

                                st.write(f"**{applicant_name}**")

                                st.caption(
                                    f"{applicant.status.capitalize()} · "
                                    f"{applicant.created_at.strftime('%B %d, %Y')}"
                                )

                                if applicant.status == "pending":

                                    accept_col, reject_col = st.columns(2)

                                    with accept_col:

                                        if st.button(
                                            "Accept",
                                            key=f"accept_app_{applicant.id}"
                                        ):

                                            db = SessionLocal()

                                            try:

                                                row = db.get(
                                                    VacancyApplication,
                                                    applicant.id
                                                )

                                                row.status = "accepted"

                                                db.commit()

                                            finally:

                                                db.close()

                                            st.rerun()

                                    with reject_col:

                                        if st.button(
                                            "Reject",
                                            key=f"reject_app_{applicant.id}"
                                        ):

                                            db = SessionLocal()

                                            try:

                                                row = db.get(
                                                    VacancyApplication,
                                                    applicant.id
                                                )

                                                row.status = "rejected"

                                                db.commit()

                                            finally:

                                                db.close()

                                            st.rerun()

                                st.divider()


        st.divider()

        st.subheader("CV Requests Sent")

        if not cv_requests_sent:

            st.info(
                "You haven't requested any CVs yet. "
                "Find candidates on the Leaderboard."
            )

        else:

            for request in cv_requests_sent:

                with st.container(border=True):

                    employee_profile = request.employee.profile

                    candidate = (
                        employee_profile.name
                        if employee_profile and employee_profile.name
                        else request.employee.email
                    )

                    st.write(f"**{candidate}**")

                    st.caption(
                        f"{request.status.capitalize()} · "
                        f"{request.created_at.strftime('%B %d, %Y')}"
                    )

else:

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


        rank_col, points_col = st.columns(2)

        rank_col.metric(
            "Freelancer Rank" if is_freelancer else "Rank",
            f"#{rank}",
            help=(
                f"Out of {total_users} freelancers"
                if is_freelancer
                else f"Out of {total_users} users"
            )
        )

        points_col.metric(
            "Freelancer Points" if is_freelancer else "Points",
            (user.freelancer_points if is_freelancer else user.points) or 0
        )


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

        if user_role == "employee":

            st.subheader("CV Requests")

            if not cv_requests_received:

                st.info(
                    "No employers have requested your CV yet."
                )

            else:

                for request in cv_requests_received:

                    with st.container(border=True):

                        employer_profile = request.employer.profile

                        requester = (
                            employer_profile.company_name
                            if employer_profile
                            and employer_profile.company_name
                            else request.employer.email
                        )

                        st.write(f"**{requester}**")

                        st.caption(
                            f"{request.status.capitalize()} · "
                            f"{request.created_at.strftime('%B %d, %Y')}"
                        )

                        if request.message:

                            st.write(request.message)

                        if request.status == "pending":

                            col1, col2 = st.columns(2)

                            with col1:

                                if st.button(
                                    "Accept",
                                    key=f"accept_{request.id}"
                                ):

                                    db = SessionLocal()

                                    try:

                                        row = db.get(
                                            CVRequest,
                                            request.id
                                        )

                                        row.status = "accepted"

                                        db.commit()

                                    finally:

                                        db.close()

                                    st.rerun()

                            with col2:

                                if st.button(
                                    "Decline",
                                    key=f"decline_{request.id}"
                                ):

                                    db = SessionLocal()

                                    try:

                                        row = db.get(
                                            CVRequest,
                                            request.id
                                        )

                                        row.status = "declined"

                                        db.commit()

                                    finally:

                                        db.close()

                                    st.rerun()


        st.divider()

        st.subheader("My Applications")

        if not my_applications:

            st.info(
                "You haven't applied for any vacancies yet. "
                "Browse openings on the Companies page."
            )

        else:

            for application in my_applications:

                with st.container(border=True):

                    vacancy = application.vacancy

                    employer_profile = (
                        vacancy.user.profile
                        if vacancy and vacancy.user
                        else None
                    )

                    company = (
                        employer_profile.company_name
                        if employer_profile
                        and employer_profile.company_name
                        else "A company"
                    )

                    st.write(
                        f"**{vacancy.title if vacancy else 'Vacancy'}**"
                        f" — {company}"
                    )

                    st.caption(
                        f"{application.status.capitalize()} · "
                        f"{application.created_at.strftime('%B %d, %Y')}"
                    )


        if is_freelancer:

            st.divider()

            st.subheader("My Gigs")

            st.caption(
                "Gigs are separate from the points and ranking system."
            )

            if st.button("➕ Create Gig"):

                st.switch_page("pages/AddGig.py")

            if not gigs:

                st.info(
                    "You haven't created any gigs yet."
                )

            else:

                for gig in gigs:

                    with st.container(border=True):

                        st.markdown(f"**{gig.title}**")

                        status_label = (
                            "Active"
                            if gig.status == 1
                            else "Paused"
                        )

                        meta = [
                            value
                            for value in [
                                status_label,
                                gig.category,
                                f"💰 {gig.price}" if gig.price else None,
                                f"⏱️ {gig.delivery_time}"
                                if gig.delivery_time
                                else None,
                                gig.created_at.strftime("%B %d, %Y")
                            ]
                            if value
                        ]

                        st.caption(" · ".join(meta))

                        if gig.image_path:

                            st.image(
                                gig.image_path,
                                width=240
                            )

                        st.write(gig.description)

                        if gig.status == 1:

                            if st.button(
                                "Pause gig",
                                key=f"pause_gig_{gig.id}"
                            ):

                                db = SessionLocal()

                                try:

                                    row = db.get(Gig, gig.id)

                                    row.status = 0

                                    db.commit()

                                finally:

                                    db.close()

                                st.rerun()

                        else:

                            if st.button(
                                "Activate gig",
                                key=f"activate_gig_{gig.id}"
                            ):

                                db = SessionLocal()

                                try:

                                    row = db.get(Gig, gig.id)

                                    row.status = 1

                                    db.commit()

                                finally:

                                    db.close()

                                st.rerun()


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

                    if post.category:

                        st.caption(
                            f"{post.category} · "
                            f"+{post.points_awarded or 0} points"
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
