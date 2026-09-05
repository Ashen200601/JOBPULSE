import streamlit as st


_STYLE = """
<style>

    /* ---- app background: deep navy with a soft blue glow ---- */
    [data-testid="stAppViewContainer"] {
        background:
            radial-gradient(1100px 550px at 15% -10%,
                rgba(59, 130, 246, 0.16), transparent 60%),
            radial-gradient(900px 500px at 100% 0%,
                rgba(37, 99, 235, 0.10), transparent 55%),
            #0B1220;
    }

    [data-testid="stHeader"] {
        background: transparent;
    }


    /* ---- hide default multipage nav sidebar (custom navbar replaces it) ---- */
    [data-testid="stSidebar"] {
        display: none;
    }

    [data-testid="collapsedControl"] {
        display: none;
    }

    .block-container {
        padding-top: 2.5rem;
        max-width: 1100px;
    }


    /* ---- headings ---- */
    h1 {
        color: #F3F7FC;
        font-weight: 700;
        letter-spacing: -0.5px;
    }

    h2, h3, h4 {
        color: #DCE7F5;
        font-weight: 600;
    }


    /* ---- buttons: modern blue ---- */
    .stButton > button,
    [data-testid="stFormSubmitButton"] button {
        background: linear-gradient(135deg, #3B82F6, #2563EB);
        color: #FFFFFF;
        border: 1px solid rgba(255, 255, 255, 0.10);
        border-radius: 10px;
        padding: 0.45rem 0.85rem;
        font-weight: 600;
        font-size: 0.9rem;
        white-space: nowrap;
        box-shadow: 0 4px 14px rgba(37, 99, 235, 0.35);
        transition: transform 0.05s ease,
            box-shadow 0.15s ease, filter 0.15s ease;
    }

    .stButton > button:hover,
    [data-testid="stFormSubmitButton"] button:hover {
        filter: brightness(1.08);
        box-shadow: 0 6px 22px rgba(37, 99, 235, 0.48);
        border-color: rgba(255, 255, 255, 0.20);
        color: #FFFFFF;
    }

    .stButton > button:active,
    [data-testid="stFormSubmitButton"] button:active {
        transform: translateY(1px);
    }


    /* ---- bordered containers -> elevated cards ---- */
    div[data-testid="stVerticalBlockBorderWrapper"] {
        background: #131C2E;
        border: 1px solid rgba(120, 160, 220, 0.18) !important;
        border-radius: 14px;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.28);
    }


    /* ---- metric cards ---- */
    div[data-testid="stMetric"] {
        background: #131C2E;
        border: 1px solid rgba(120, 160, 220, 0.18);
        border-radius: 14px;
        padding: 14px 18px;
    }

    div[data-testid="stMetricValue"] {
        color: #60A5FA;
    }


    /* ---- inputs ---- */
    .stTextInput input,
    .stTextArea textarea,
    .stDateInput input,
    .stNumberInput input,
    [data-baseweb="select"] > div {
        background-color: #0F1826 !important;
        border-radius: 10px;
        border: 1px solid rgba(120, 160, 220, 0.20);
        color: #E6EDF6;
    }


    /* ---- misc ---- */
    hr {
        border-color: rgba(120, 160, 220, 0.25) !important;
    }

    a, a:visited {
        color: #60A5FA;
    }

    [data-testid="stExpander"] {
        border-radius: 12px;
        border: 1px solid rgba(120, 160, 220, 0.18);
    }

</style>
"""


def apply_style():

    st.markdown(
        _STYLE,
        unsafe_allow_html=True
    )
