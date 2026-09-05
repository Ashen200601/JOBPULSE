import base64
import os

import streamlit as st

from database.connection import SessionLocal
from sqlalchemy import func
from sqlalchemy.orm import joinedload
from data.UserProfile import UserProfile
from data.Vacancy import Vacancy
from data.VacancyApplication import VacancyApplication
from components.navbar import navbar


if not st.session_state.get("logged_in", False):

    st.switch_page("pages/LoginPage.py")


viewer_id = st.session_state["user_id"]

is_employee = st.session_state.get("user_role") == "employee"


navbar()

st.title("Companies")

st.write(
    "Browse companies hiring on JOB PULSE."
)


st.markdown(
    """
    <style>
        .company-logo {
            width: 56px;
            height: 56px;
            border-radius: 50%;
            background-size: cover;
            background-position: center;
            flex-shrink: 0;
        }

        .company-logo-fallback {
            display: flex;
            align-items: center;
            justify-content: center;
            background: linear-gradient(135deg, #3B82F6, #2563EB);
            color: #FFFFFF;
            font-weight: 700;
            font-size: 1.3rem;
        }

        .company-name {
            font-size: 1.15rem;
            font-weight: 700;
            color: #F3F7FC;
        }

        .company-meta {
            font-size: 0.82rem;
            color: #7C8BA1;
            margin-top: 0.1rem;
        }

        .vacancy-badge-row {
            display: flex;
            flex-wrap: wrap;
            gap: 0.4rem;
            margin: 0.5rem 0 0.7rem;
        }

        .vacancy-badge {
            display: inline-block;
            padding: 0.2rem 0.65rem;
            border-radius: 999px;
            background: rgba(120, 160, 220, 0.12);
            border: 1px solid rgba(120, 160, 220, 0.22);
            color: #A9B7CC;
            font-size: 0.75rem;
            font-weight: 500;
        }

        .vacancy-badge.is-tag {
            background: rgba(59, 130, 246, 0.12);
            border-color: rgba(59, 130, 246, 0.22);
            color: #93C5FD;
        }

        [data-testid="stDialog"] [data-testid="stImage"] img,
        .company-vacancy-image img {
            border-radius: 12px;
            box-shadow: 0 8px 20px rgba(0, 0, 0, 0.35);
        }

        [data-testid="stDialog"] div[data-testid="stVerticalBlockBorderWrapper"] {
            margin-bottom: 1.1rem;
        }

        .vacancy-title {
            font-size: 1.3rem;
            font-weight: 700;
            color: #F3F7FC;
            margin-bottom: 0.6rem;
        }

        .vacancy-section-label {
            font-size: 0.72rem;
            font-weight: 700;
            color: #7C8BA1;
            text-transform: uppercase;
            letter-spacing: 0.6px;
            margin: 1rem 0 0.3rem;
        }

        [data-testid="stDialog"] .stButton > button {
            margin-top: 0.6rem;
        }
    </style>
    """,
    unsafe_allow_html=True
)


def render_company_logo(name, photo_path):

    if photo_path and os.path.exists(photo_path):

        with open(photo_path, "rb") as f:
            photo_b64 = base64.b64encode(f.read()).decode()

        photo_ext = (
            os.path.splitext(photo_path)[1].lstrip(".")
            or "jpeg"
        )

        st.markdown(
            f"""
            <div class="company-logo"
                 style="background-image:url('data:image/{photo_ext};base64,{photo_b64}')">
            </div>
            """,
            unsafe_allow_html=True
        )

    else:

        initial = name[:1].upper() if name else "?"

        st.markdown(
            f'<div class="company-logo company-logo-fallback">{initial}</div>',
            unsafe_allow_html=True
        )


db = SessionLocal()

try:

    companies = db.query(UserProfile).filter(
        UserProfile.company_name.isnot(None),
        UserProfile.company_name != ""
    ).order_by(
        UserProfile.company_name
    ).all()

    active_counts = dict(
        db.query(
            Vacancy.user_id,
            func.count(Vacancy.id)
        ).filter(
            Vacancy.status == 1
        ).group_by(
            Vacancy.user_id
        ).all()
    )

finally:

    db.close()


@st.dialog("Vacancies", width="large")
def show_vacancies(company_user_id, company_name):

    db = SessionLocal()

    try:

        vacancies = db.query(Vacancy).options(
            joinedload(Vacancy.specializations)
        ).filter(
            Vacancy.user_id == company_user_id,
            Vacancy.status == 1
        ).order_by(
            Vacancy.created_at.desc()
        ).all()

        applied_ids = set()

        if is_employee:

            applied_ids = {
                application.vacancy_id
                for application in db.query(VacancyApplication).filter(
                    VacancyApplication.employee_id == viewer_id
                ).all()
            }

    finally:

        db.close()

    st.markdown(
        f'<span class="company-name">{company_name}</span>',
        unsafe_allow_html=True
    )

    st.write("")

    for vacancy in vacancies:

        with st.container(border=True):

            st.markdown(
                f'<div class="vacancy-title">{vacancy.title}</div>',
                unsafe_allow_html=True
            )

            meta = [
                value
                for value in [
                    vacancy.employment_type,
                    vacancy.location,
                    vacancy.salary_range
                ]
                if value
            ]

            tags = [
                specialization.name
                for specialization in vacancy.specializations
            ]

            if meta or tags:

                badges_html = "".join(
                    f'<span class="vacancy-badge">{value}</span>'
                    for value in meta
                ) + "".join(
                    f'<span class="vacancy-badge is-tag">🏷️ {tag}</span>'
                    for tag in tags
                )

                st.markdown(
                    f'<div class="vacancy-badge-row">{badges_html}</div>',
                    unsafe_allow_html=True
                )

            if vacancy.image_path:

                st.image(
                    vacancy.image_path,
                    width=320
                )

            st.markdown(
                '<div class="vacancy-section-label">Description</div>',
                unsafe_allow_html=True
            )

            st.write(vacancy.description)

            if vacancy.requirements:

                st.markdown(
                    '<div class="vacancy-section-label">Requirements</div>',
                    unsafe_allow_html=True
                )

                st.write(vacancy.requirements)

            if is_employee:

                if vacancy.id in applied_ids:

                    st.success("You have applied for this vacancy.")

                elif st.button(
                    "Apply",
                    key=f"apply_{vacancy.id}",
                    use_container_width=True
                ):

                    db = SessionLocal()

                    try:

                        db.add(
                            VacancyApplication(
                                vacancy_id=vacancy.id,
                                employee_id=viewer_id
                            )
                        )

                        db.commit()

                        st.success("Application submitted!")

                        st.rerun()

                    except Exception as e:

                        db.rollback()

                        st.error(f"Could not apply: {e}")

                    finally:

                        db.close()


if not companies:

    st.info(
        "No companies have set up a profile yet."
    )

else:

    for company in companies:

        active_count = active_counts.get(company.user_id, 0)

        with st.container(border=True):

            logo_col, info_col = st.columns(
                [1, 6],
                vertical_alignment="center"
            )

            with logo_col:

                render_company_logo(
                    company.company_name,
                    company.profile_photo
                )

            with info_col:

                details = [
                    value
                    for value in [
                        company.company_location,
                        company.company_website
                    ]
                    if value
                ]

                st.markdown(
                    f"""
                    <div class="company-name">{company.company_name}</div>
                    {f'<div class="company-meta">{" · ".join(details)}</div>' if details else ""}
                    """,
                    unsafe_allow_html=True
                )

                if company.company_description:

                    st.write(company.company_description)

                if active_count:

                    if st.button(
                        f"View {active_count} "
                        f"{'vacancy' if active_count == 1 else 'vacancies'}",
                        key=f"vacancies_{company.user_id}"
                    ):

                        show_vacancies(
                            company.user_id,
                            company.company_name
                        )

                else:

                    st.caption("No active vacancies")
