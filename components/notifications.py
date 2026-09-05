import streamlit as st

from sqlalchemy.orm import joinedload

from database.connection import SessionLocal
from data.User import User
from data.CVRequest import CVRequest
from data.VacancyApplication import VacancyApplication
from data.Vacancy import Vacancy


def get_notification_data(user_id, user_role):

    is_employer = user_role == "employer"

    db = SessionLocal()

    try:

        pending_cv_requests = db.query(CVRequest).options(
            joinedload(CVRequest.employer)
                .joinedload(User.profile)
        ).filter(
            CVRequest.employee_id == user_id,
            CVRequest.status == "pending"
        ).order_by(
            CVRequest.created_at.desc()
        ).all()

        resolved_applications = db.query(VacancyApplication).options(
            joinedload(VacancyApplication.vacancy)
                .joinedload(Vacancy.user)
                .joinedload(User.profile)
        ).filter(
            VacancyApplication.employee_id == user_id,
            VacancyApplication.status.in_(["accepted", "rejected"])
        ).order_by(
            VacancyApplication.created_at.desc()
        ).all()

        current_user = db.query(User).options(
            joinedload(User.profile)
        ).filter(
            User.id == user_id
        ).first()

    finally:

        db.close()

    profile_incomplete = (
        not current_user
        or not current_user.profile
        or (
            not current_user.profile.company_name
            if is_employer
            else not (
                current_user.profile.name
                and current_user.profile.address
                and current_user.profile.profile_photo
            )
        )
    )

    setup_page = (
        "pages/CompanyProfile.py"
        if is_employer
        else "pages/SetupAcoount.py"
    )

    notification_count = (
        len(pending_cv_requests)
        + len(resolved_applications)
        + (1 if profile_incomplete else 0)
    )

    return {
        "count": notification_count,
        "profile_incomplete": profile_incomplete,
        "setup_page": setup_page,
        "pending_cv_requests": pending_cv_requests,
        "resolved_applications": resolved_applications
    }


def render_notifications_dropdown(data):

    with st.container(key="navbar_notif_dropdown"):

        st.markdown(
            """
            <style>
                .st-key-navbar_notif_dropdown {
                    position: fixed;
                    top: 88px;
                    right: 24px;
                    width: 320px;
                    max-height: calc(100vh - 120px);
                    overflow-y: auto;
                    background: #131C2E;
                    border: 1px solid rgba(120, 160, 220, 0.18);
                    border-radius: 16px;
                    padding: 1.1rem 1.2rem 1.3rem;
                    box-shadow: 0 16px 40px rgba(0, 0, 0, 0.45);
                    z-index: 999;
                }

                .notif-header {
                    display: flex;
                    align-items: center;
                    justify-content: space-between;
                    margin-bottom: 0.9rem;
                }

                .notif-title {
                    font-size: 1rem;
                    font-weight: 700;
                    color: #F3F7FC;
                }

                .notif-badge {
                    background: linear-gradient(135deg, #3B82F6, #2563EB);
                    color: #FFFFFF;
                    font-size: 0.72rem;
                    font-weight: 700;
                    border-radius: 999px;
                    padding: 0.15rem 0.55rem;
                }

                .notif-empty {
                    font-size: 0.82rem;
                    color: #7C8BA1;
                    padding: 0.5rem 0;
                }

                .notif-item {
                    display: flex;
                    gap: 0.65rem;
                    padding: 0.65rem 0;
                    border-bottom: 1px solid rgba(120, 160, 220, 0.12);
                }

                .notif-item:last-of-type {
                    border-bottom: none;
                }

                .notif-icon {
                    flex-shrink: 0;
                    width: 30px;
                    height: 30px;
                    border-radius: 50%;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    font-size: 0.9rem;
                }

                .notif-icon.is-info { background: rgba(59, 130, 246, 0.16); }
                .notif-icon.is-success { background: rgba(16, 185, 129, 0.16); }
                .notif-icon.is-error { background: rgba(239, 68, 68, 0.16); }
                .notif-icon.is-warning { background: rgba(245, 158, 11, 0.16); }

                .notif-text {
                    font-size: 0.83rem;
                    line-height: 1.4;
                    color: #DCE7F5;
                }

                .notif-date {
                    font-size: 0.72rem;
                    color: #7C8BA1;
                    margin-top: 0.2rem;
                }

                .st-key-navbar_notif_dropdown .stButton > button {
                    margin-top: 0.4rem;
                    padding: 0.4rem 0.8rem;
                    font-size: 0.82rem;
                }
            </style>
            """,
            unsafe_allow_html=True
        )

        st.markdown(
            f"""
            <div class="notif-header">
                <span class="notif-title">🔔 Notifications</span>
                <span class="notif-badge">{data['count']}</span>
            </div>
            """,
            unsafe_allow_html=True
        )

        if data["count"] == 0:

            st.markdown(
                '<div class="notif-empty">You\'re all caught up — no new notifications.</div>',
                unsafe_allow_html=True
            )

            return

        items_html = ""

        if data["profile_incomplete"]:

            items_html += """
            <div class="notif-item">
                <div class="notif-icon is-warning">⚠️</div>
                <div>
                    <div class="notif-text">Your account isn't fully set up yet</div>
                </div>
            </div>
            """

        for request in data["pending_cv_requests"]:

            employer_profile = request.employer.profile

            requester = (
                employer_profile.company_name
                if employer_profile and employer_profile.company_name
                else request.employer.email
            )

            date_text = request.created_at.strftime("%b %d, %Y")

            items_html += f"""
            <div class="notif-item">
                <div class="notif-icon is-info">📄</div>
                <div>
                    <div class="notif-text"><b>{requester}</b> requested your CV</div>
                    <div class="notif-date">{date_text}</div>
                </div>
            </div>
            """

        for application in data["resolved_applications"]:

            vacancy = application.vacancy

            employer_profile = (
                vacancy.user.profile
                if vacancy and vacancy.user
                else None
            )

            company = (
                employer_profile.company_name
                if employer_profile and employer_profile.company_name
                else "A company"
            )

            title = vacancy.title if vacancy else "a vacancy"

            date_text = application.created_at.strftime("%b %d, %Y")

            is_accepted = application.status == "accepted"

            icon_class = "is-success" if is_accepted else "is-error"

            icon = "✅" if is_accepted else "❌"

            verb = "accepted" if is_accepted else "rejected"

            items_html += f"""
            <div class="notif-item">
                <div class="notif-icon {icon_class}">{icon}</div>
                <div>
                    <div class="notif-text">Your application to <b>{title}</b>
                        at {company} was {verb}</div>
                    <div class="notif-date">{date_text}</div>
                </div>
            </div>
            """

        st.markdown(items_html, unsafe_allow_html=True)

        if data["profile_incomplete"]:

            if st.button(
                "Complete Setup",
                use_container_width=True,
                key="notif_complete_setup"
            ):
                st.switch_page(data["setup_page"])

        if data["pending_cv_requests"]:

            if st.button(
                "Respond to CV requests",
                use_container_width=True,
                key="notif_respond_cv"
            ):
                st.switch_page("pages/Account.py")
