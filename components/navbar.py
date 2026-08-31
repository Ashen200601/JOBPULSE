
import streamlit as st


def navbar():

    # Top navigation
    col1, col2, col3, col4, col5 = st.columns(
        [4, 1.5, 1.5, 1.5, 1.5]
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

    # Account
    with col4:
        if st.button("Account", use_container_width=True):
            st.switch_page("pages/Account.py")

    # Setup Account
    with col5:
        if st.button("Profile", use_container_width=True):
            st.switch_page("pages/SetupAcoount.py")

    st.divider()

