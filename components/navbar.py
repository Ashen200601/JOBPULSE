import streamlit as st

from components.style import apply_style


def navbar():

    apply_style()

    # Top navigation
    (
        col1,
        col2,
        col3,
        col4,
        col5,
        col6,
        col7
    ) = st.columns(
        [2.4, 1, 1, 1.35, 1.5, 1.1, 1]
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

    # Leaderboard
    with col5:
        if st.button("Leaderboard", use_container_width=True):
            st.switch_page("pages/Leaderboard.py")

    # Account
    with col6:
        if st.button("Account", use_container_width=True):
            st.switch_page("pages/Account.py")

    # Setup Account
    with col7:
        if st.button("Profile", use_container_width=True):
            st.switch_page("pages/SetupAcoount.py")

    st.divider()
