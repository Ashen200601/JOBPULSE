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

    st.caption(company_name)

    for vacancy in vacancies:

        with st.container(border=True):

            st.markdown(f"### {vacancy.title}")

            meta = [
                value
                for value in [
                    vacancy.employment_type,
                    vacancy.location,
                    vacancy.salary_range
                ]
                if value
            ]

            if meta:

                st.caption(" · ".join(meta))

            if vacancy.specializations:

                st.caption(
                    "🏷️ "
                    + ", ".join(
                        specialization.name
                        for specialization in vacancy.specializations
                    )
                )

            if vacancy.image_path:

                st.image(
                    vacancy.image_path,
                    width=240
                )

            st.write(vacancy.description)

            if vacancy.requirements:

                st.markdown("**Requirements**")

                st.write(vacancy.requirements)

            if is_employee:

                if vacancy.id in applied_ids:

                    st.success("You have applied for this vacancy.")

                elif st.button(
                    "Apply",
                    key=f"apply_{vacancy.id}"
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

            logo_col, info_col = st.columns([1, 6])

            with logo_col:

                if company.profile_photo:

                    st.image(
                        company.profile_photo,
                        width=64
                    )

                else:

                    st.markdown("## 🏢")

            with info_col:

                st.markdown(f"### {company.company_name}")

                details = [
                    value
                    for value in [
                        company.company_location,
                        company.company_website
                    ]
                    if value
                ]

                if details:

                    st.caption(" · ".join(details))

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
