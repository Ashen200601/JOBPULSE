import streamlit as st
st.set_page_config(page_title="Signup - JOBPULSE", layout="centered")
st.markdown("<h2 style='text-align: center;'>Begin Your Journey</h2>",unsafe_allow_html=True)
with st.form("signup_form"):
    full_name = st.text_input("Full Name")
    email = st.text_input("Email Address")
    password = st.text_input("Password", type="password")
    confirm_password = st.text_input("Confirm Password", type="password")
    submit = st.form_submit_button("Sign Up", use_container_width=True)
if submit:
    if not full_name or not email or not password:
        st.error("Please fill in all required fields.")
    elif password != confirm_password:
        st.error("Passwords do not match.")
    else:
        st.success("Account created successfully!")
st.divider()
col1, col2, col3 = st.columns([1, 1, 1])
with col2:
    if st.button("Back to Home", use_container_width=True):
        st.switch_page("main.py")