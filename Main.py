import base64

import streamlit as st

from database.connection import Base, engine
from data.Role import Role
from data.User import User
from data.Specilizations import Specilizations
from data.UserProfile import UserProfile
from data.Post import Post
from data.Vacancy import Vacancy
from data.VacancyApplication import VacancyApplication
from data.Gig import Gig
from data.GigOrder import GigOrder
from data.CVRequest import CVRequest
from data.data import seed_roles
from components.navbar import navbar

Base.metadata.create_all(bind=engine)

seed_roles()

navbar()

if not st.session_state.get("logged_in", False):

    st.switch_page("pages/LoginPage.py")


with open("images/hero.svg", "rb") as f:
    hero_b64 = base64.b64encode(f.read()).decode()

with open("images/about.svg", "rb") as f:
    about_b64 = base64.b64encode(f.read()).decode()

with st.container(key="hero_container"):

    st.markdown(
        f"""
        <style>
            html {{
                scroll-behavior: smooth;
            }}

            [data-testid="stSidebar"] {{
                display: none;
            }}

            [data-testid="collapsedControl"] {{
                display: none;
            }}

            .block-container:has(.st-key-hero_container) {{
                max-width: 100% !important;
                padding-left: 2rem !important;
                padding-right: 2rem !important;
            }}

            .st-key-hero_container {{
                position: relative;
                margin-bottom: 3rem;
            }}

            @keyframes hero-in {{
                from {{ opacity: 0; transform: scale(0.98); }}
                to   {{ opacity: 1; transform: scale(1); }}
            }}

            .st-key-hero_container .hero {{
                position: relative;
                width: calc(100% + 4rem);
                margin-left: -2rem;
                margin-right: -2rem;
                height: 560px;
                border-radius: 22px;
                background-image: url("data:image/svg+xml;base64,{hero_b64}");
                background-size: cover;
                background-position: center;
                box-shadow: 0 24px 60px rgba(0, 0, 0, 0.45);
                animation: hero-in 0.9s ease-out both;
            }}

            @keyframes cta-in {{
                from {{ opacity: 0; transform: translate(-50%, 16px); }}
                to   {{ opacity: 1; transform: translate(-50%, 0); }}
            }}

            .hero-cta, .hero-cta:visited {{
                position: absolute;
                left: 50%;
                top: 300px;
                z-index: 2;
                display: inline-block;
                background: linear-gradient(135deg, #3B82F6, #2563EB);
                color: #FFFFFF !important;
                text-decoration: none !important;
                border: 1px solid rgba(255, 255, 255, 0.10);
                border-radius: 12px;
                padding: 0.85rem 2.2rem;
                font-weight: 600;
                font-size: 1.05rem;
                letter-spacing: 0.2px;
                box-shadow: 0 4px 14px rgba(37, 99, 235, 0.35);
                transition: filter 0.15s ease, box-shadow 0.15s ease, transform 0.15s ease;
                animation: cta-in 0.6s ease-out 0.45s both;
            }}

            .hero-cta:hover {{
                filter: brightness(1.08);
                box-shadow: 0 6px 22px rgba(37, 99, 235, 0.48);
                color: #FFFFFF !important;
                text-decoration: none !important;
                transform: translate(-50%, -2px);
            }}

            .hero-cta:active {{
                transform: translate(-50%, 1px) scale(0.97);
                filter: brightness(0.96);
            }}

            @keyframes scroll-cue-bounce {{
                0%, 100% {{ transform: translate(-50%, 0); opacity: 0.55; }}
                50%      {{ transform: translate(-50%, 8px); opacity: 1; }}
            }}

            .scroll-cue {{
                position: absolute;
                left: 50%;
                bottom: 22px;
                z-index: 2;
                width: 34px;
                height: 34px;
                border: 1px solid rgba(255, 255, 255, 0.35);
                border-radius: 50%;
                display: flex;
                align-items: center;
                justify-content: center;
                color: #FFFFFF;
                text-decoration: none;
                animation: scroll-cue-bounce 2s ease-in-out infinite,
                    cta-in 0.6s ease-out 0.7s both;
            }}
        </style>

        <div class="hero">
            <a class="hero-cta" href="#about">Get Started</a>
            <a class="scroll-cue" href="#about" aria-label="Scroll to About">&#8595;</a>
        </div>
        """,
        unsafe_allow_html=True
    )


st.markdown(
    """
    <style>
        @keyframes page-load-bar {
            0%   { width: 0%; opacity: 1; }
            65%  { width: 100%; opacity: 1; }
            100% { width: 100%; opacity: 0; }
        }

        @keyframes page-load-flash {
            0%   { opacity: 0; }
            15%  { opacity: 1; }
            100% { opacity: 0; }
        }

        .page-transition-bar,
        .page-transition-flash {
            position: fixed;
            top: 0;
            left: 0;
            pointer-events: none;
            z-index: 9999;
        }

        .page-transition-bar {
            height: 3px;
            width: 0;
            background: linear-gradient(90deg, #2563EB, #60A5FA, #2563EB);
            box-shadow: 0 0 12px rgba(96, 165, 250, 0.8);
        }

        .page-transition-flash {
            width: 100%;
            height: 100%;
            background: radial-gradient(
                circle at 50% 0%,
                rgba(59, 130, 246, 0.18),
                transparent 60%
            );
            opacity: 0;
        }

        #about:target .page-transition-bar {
            animation: page-load-bar 0.9s ease-out both;
        }

        #about:target .page-transition-flash {
            animation: page-load-flash 0.9s ease-out both;
        }
    </style>

    <div id="about">
        <div class="page-transition-bar"></div>
        <div class="page-transition-flash"></div>
    </div>
    """,
    unsafe_allow_html=True
)

about_left, about_right = st.columns(
    [1, 1.15],
    gap="large"
)

with about_left:

    with st.container(key="about_text"):

        st.markdown(
            '<span class="about-kicker">Why JobPulse</span>',
            unsafe_allow_html=True
        )

        st.markdown("## About JobPulse")

        st.write(
            "JobPulse connects university students with internships, entry-level "
            "roles, and freelance gigs that fit around their major, campus, and "
            "class schedule. Build a profile, share your work, and earn points "
            "that move you up the leaderboard — so employers and clients come "
            "looking for you instead of the other way around."
        )

        st.markdown(
            "- **Employee Feed** — share projects and experience, earn points for it\n"
            "- **Gigs & Tasks** — freelancers pick up paid work directly from clients\n"
            "- **Leaderboard** — top talent gets discovered by employers first"
        )

with about_right:

    st.markdown(
        f"""
        <style>
            @keyframes reveal-up {{
                from {{ opacity: 0; transform: translateY(32px); }}
                to   {{ opacity: 1; transform: translateY(0); }}
            }}

            .about-kicker {{
                display: inline-block;
                padding: 0.3rem 0.9rem;
                border-radius: 999px;
                background: #1F1F1F;
                border: 1px solid #3A3A3A;
                color: #93C5FD;
                font-size: 0.75rem;
                font-weight: 600;
                letter-spacing: 0.6px;
                text-transform: uppercase;
            }}

            .st-key-about_text > .stElementContainer:nth-child(1),
            .st-key-about_text > .stElementContainer:nth-child(2),
            .st-key-about_text > .stElementContainer:nth-child(3),
            .about-image {{
                animation: reveal-up 0.7s ease-out both;
                animation-timeline: view();
                animation-range: entry 0% cover 30%;
            }}

            .st-key-about_text > .stElementContainer:nth-child(1) {{ animation-delay: 0s; }}
            .st-key-about_text > .stElementContainer:nth-child(2) {{ animation-delay: 0.1s; }}
            .st-key-about_text > .stElementContainer:nth-child(3) {{ animation-delay: 0.2s; }}

            .st-key-about_text ul li {{
                animation: reveal-up 0.6s ease-out both;
                animation-timeline: view();
                animation-range: entry 0% cover 30%;
            }}

            .st-key-about_text ul li:nth-child(1) {{ animation-delay: 0.3s; }}
            .st-key-about_text ul li:nth-child(2) {{ animation-delay: 0.38s; }}
            .st-key-about_text ul li:nth-child(3) {{ animation-delay: 0.46s; }}

            .about-image {{
                animation-delay: 0.12s;
                height: 340px;
                border-radius: 18px;
                background-image: url("data:image/svg+xml;base64,{about_b64}");
                background-size: cover;
                background-position: right center;
                box-shadow: 0 16px 40px rgba(0, 0, 0, 0.35);
                transition: transform 0.25s ease, box-shadow 0.25s ease;
            }}

            .about-image:hover {{
                transform: translateY(-6px);
                box-shadow: 0 22px 50px rgba(0, 0, 0, 0.5);
            }}
        </style>

        <div class="about-image"></div>
        """,
        unsafe_allow_html=True
    )

with st.container(key="roles_container"):

    st.markdown(
        '<span class="about-kicker">For Every Role</span>',
        unsafe_allow_html=True
    )

    st.markdown("## Built For Everyone")

    st.write(
        "Whether you're looking for work, hiring talent, or freelancing on "
        "the side, JobPulse has a place for you."
    )

    st.markdown(
        """
        <style>
            @keyframes role-reveal-up {
                from { opacity: 0; transform: translateY(32px); }
                to   { opacity: 1; transform: translateY(0); }
            }

            .role-card {
                position: relative;
                aspect-ratio: 4 / 5;
                border-radius: 20px 20px 0 0;
                overflow: hidden;
                background-size: cover;
                background-position: center;
                box-shadow: 0 16px 40px rgba(0, 0, 0, 0.35);
                transition: transform 0.25s ease, box-shadow 0.25s ease;
                animation: role-reveal-up 0.7s ease-out both;
                animation-timeline: view();
                animation-range: entry 0% cover 30%;
            }

            .st-key-roles_container [data-testid="column"] .stButton > button {
                border-radius: 0 0 14px 14px;
                margin-top: -0.5rem;
            }

            .role-card:hover {
                transform: translateY(-8px);
                box-shadow: 0 22px 50px rgba(0, 0, 0, 0.5);
            }

            .role-card-text {
                position: absolute;
                left: 0;
                right: 0;
                bottom: 0;
                height: 30%;
                display: flex;
                flex-direction: column;
                justify-content: center;
                padding: 0 1.4rem;
            }

            .role-card-title {
                font-size: 1.15rem;
                font-weight: 700;
                color: #F5F5F5;
                margin-bottom: 0.35rem;
            }

            .role-card-desc {
                font-size: 0.85rem;
                line-height: 1.4;
                color: #A8A8A8;
            }
        </style>
        """,
        unsafe_allow_html=True
    )

    roles = [
        ("role_employee.svg", "Employee", "Build your profile, share your work, and climb the leaderboard so employers come looking for you.", "pages/EmployeeFeed.py"),
        ("role_employer.svg", "Employer", "Post vacancies, search verified student talent, and hire based on real activity and rankings.", "pages/Companies.py"),
        ("role_freelancer.svg", "Freelancer", "Offer gigs, pick up paid tasks, and work flexible hours that fit around your schedule.", "pages/Gigs.py"),
    ]

    role_cols = st.columns(3, gap="large")

    for idx, (col, (filename, title, desc, target_page)) in enumerate(zip(role_cols, roles)):

        with open(f"images/{filename}", "rb") as f:
            role_b64 = base64.b64encode(f.read()).decode()

        with col:

            st.markdown(
                f"""
                <div class="role-card"
                     style="background-image: url('data:image/svg+xml;base64,{role_b64}'); animation-delay: {idx * 0.12}s;">
                    <div class="role-card-text">
                        <div class="role-card-title">{title}</div>
                        <div class="role-card-desc">{desc}</div>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )

            if st.button(
                "Get Started",
                key=f"role_cta_{filename}",
                use_container_width=True
            ):
                st.switch_page(target_page)

st.markdown('<div style="height: 6rem;"></div>', unsafe_allow_html=True)
