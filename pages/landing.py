import streamlit as st

# Step 1: Set page title
st.set_page_config(page_title="JOBPULSE")
st.markdown("<h1 style='text-align: center;'>JOBPULSE</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center;'>A skill based job platform</p>", unsafe_allow_html=True)
st.write("---")  # Adds a simple line under the title

col1, col2, col3 = st.columns([1, 1, 1])

with col2:
    st.button("Login", use_container_width=True)
with col2:
    if st.button("Signup", use_container_width=True):
        st.switch_page("pages/signup.py")