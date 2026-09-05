import streamlit as st

from components.style import apply_style
from components.notifications import (
    get_notification_data,
    render_notifications_dropdown
)


def navbar():

    apply_style()

    (
        col1,
        col2,
        col3,
        col4,
        col5,
        col6,
        col7,
        col8,
        col9
    ) = st.columns(
        [1.7, 1, 1, 1.35, 1, 1.1, 1.5, 1.1, 1]
    )

    # Logo
    with col1:
        st.markdown("### JOB PULSE")

    # Home
    with col2:
        if st.button("Home", use_container_width=True):
            st.switch_page("Main.py")

    # Employee Feed
    with col3:
        if st.button("Feed", use_container_width=True):
            st.switch_page("pages/EmployeeFeed.py")

    # Companies
    with col4:
        if st.button("Companies", use_container_width=True):
            st.switch_page("pages/Companies.py")

    # Gigs
    with col5:
        if st.button("Gigs", use_container_width=True):
            st.switch_page("pages/Gigs.py")

    # Tasks
    with col6:
        if st.button("Tasks", use_container_width=True):
            st.switch_page("pages/Tasks.py")

    # Leaderboard
    with col7:
        if st.button("Leaderboard", use_container_width=True):
            st.switch_page("pages/Leaderboard.py")

    # Account
    with col8:
        if st.button("Account", use_container_width=True):
            st.switch_page("pages/Account.py")

    is_logged_in = st.session_state.get("logged_in", False)

    notification_data = None

    # Notifications bell
    with col9:

        if is_logged_in:

            notification_data = get_notification_data(
                st.session_state["user_id"],
                st.session_state.get("user_role")
            )

            has_unread = notification_data["count"] > 0

            bell_key = "notif_bell_active" if has_unread else "notif_bell_idle"

            st.markdown(
                """
                <style>
                    .st-key-notif_bell_active,
                    .st-key-notif_bell_idle {
                        display: flex;
                        justify-content: flex-end;
                    }

                    .st-key-notif_bell_idle .stButton > button {
                        width: 42px;
                        height: 42px;
                        padding: 0;
                        border-radius: 50%;
                        background: #1B2536;
                        border: 1px solid rgba(120, 160, 220, 0.28);
                        box-shadow: none;
                        font-size: 1.1rem;
                    }

                    .st-key-notif_bell_idle .stButton > button:hover {
                        filter: none;
                        background: #24304A;
                        border-color: rgba(120, 160, 220, 0.45);
                    }

                    @keyframes bell-pulse-ring {
                        0%   { box-shadow: 0 0 0 0 rgba(239, 68, 68, 0.55); }
                        70%  { box-shadow: 0 0 0 12px rgba(239, 68, 68, 0); }
                        100% { box-shadow: 0 0 0 0 rgba(239, 68, 68, 0); }
                    }

                    @keyframes bell-shake {
                        0%, 100% { transform: rotate(0deg); }
                        20%      { transform: rotate(-12deg); }
                        40%      { transform: rotate(10deg); }
                        60%      { transform: rotate(-8deg); }
                        80%      { transform: rotate(6deg); }
                    }

                    .st-key-notif_bell_active .stButton > button {
                        width: 44px;
                        height: 44px;
                        padding: 0;
                        border-radius: 50%;
                        background: linear-gradient(135deg, #F87171, #DC2626);
                        border: 2px solid rgba(255, 255, 255, 0.25);
                        color: #FFFFFF;
                        font-weight: 800;
                        font-size: 0.8rem;
                        letter-spacing: -0.5px;
                        animation:
                            bell-pulse-ring 2s ease-out infinite,
                            bell-shake 2.5s ease-in-out infinite;
                    }

                    .st-key-notif_bell_active .stButton > button:hover {
                        filter: brightness(1.1);
                    }
                </style>
                """,
                unsafe_allow_html=True
            )

            with st.container(key=bell_key):

                bell_label = (
                    f"🔔{notification_data['count']}"
                    if has_unread
                    else "🔔"
                )

                if st.button(
                    bell_label,
                    key="notif_bell_btn"
                ):
                    st.session_state["show_notifications"] = (
                        not st.session_state.get("show_notifications", False)
                    )

    st.divider()

    if (
        is_logged_in
        and notification_data
        and st.session_state.get("show_notifications", False)
    ):
        render_notifications_dropdown(notification_data)
