"""
interface/auth.py
-----------------
Simple username + password authentication for the Streamlit app.

Credentials are stored in the .env file (never hardcoded).
"""

import hashlib
import os
import sys
import time

import streamlit as st

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import config

INACTIVITY_TIMEOUT = config.AUTH_TIMEOUT


def _hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def _load_credentials() -> dict:
    creds = {}
    username = os.getenv("AUTH_USERNAME", "").strip()
    password = os.getenv("AUTH_PASSWORD", "").strip()

    if username and password:
        creds[username.lower()] = _hash_password(password)

    i = 1
    while True:
        username = os.getenv(f"AUTH_USER_{i}", "").strip()
        password = os.getenv(f"AUTH_PASS_{i}", "").strip()

        if not username or not password:
            break

        creds[username.lower()] = _hash_password(password)
        i += 1

    return creds


def _init_auth_state():
    defaults = {
        "authenticated": False,
        "auth_username": "",
        "last_active": time.time(),
        "lock_message": "",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def update_activity():
    st.session_state["last_active"] = time.time()


def check_timeout():
    if not st.session_state.get("authenticated", False):
        return

    elapsed = time.time() - st.session_state.get("last_active", time.time())

    if elapsed > INACTIVITY_TIMEOUT:
        st.session_state["authenticated"] = False
        st.session_state["auth_username"] = ""
        st.session_state["last_active"] = time.time()
        st.session_state["lock_message"] = (
            "Session locked after 1 minute of inactivity. Sign in again to continue."
        )
        st.session_state["chat_history"] = []
        st.session_state["last_chunks"] = []
        st.rerun()


def render_login_page():
    """Render the login page."""
    _, col, _ = st.columns([1, 1.4, 1])

    with col:
        st.markdown(
            """
            <div style='text-align:center; padding: 2.5rem 2rem 1.5rem 2rem; 
                        background-color: #FFFFFF; border-radius: 12px; 
                        border: 2px solid #0F766E; box-shadow: 0 8px 24px rgba(0,0,0,0.05);
                        margin-top: 4rem; position: relative;'>
                <div style='position: absolute; top:0; left:0; right:0; height:5px; 
                            background: linear-gradient(90deg, #0F766E, #B45309, #C2410C);
                            border-top-left-radius: 12px; border-top-right-radius: 12px;'></div>
                <h2 style='font-family:"Source Serif 4",serif; font-size: 2.1rem;
                            font-weight:700; margin: 0 0 0.5rem 0; color: #1A1F2C'>
                    PDF RAG Assistant
                </h2>
                
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown("<div style='background-color:#FFFFFF; padding: 2rem; border-radius:12px; border:1px solid #DBD7CE; margin-top:1rem; box-shadow: 0 4px 12px rgba(0,0,0,0.02);'>", unsafe_allow_html=True)

        if st.session_state.get("lock_message"):
            st.warning(st.session_state["lock_message"])
            st.session_state["lock_message"] = ""

        username = st.text_input(
            "Username",
            placeholder="Enter your system username",
            key="login_username",
        )

        password = st.text_input(
            "Password",
            type="password",
            placeholder="Enter your security token",
            key="login_password",
        )

        st.markdown("<div style='margin-top: 1.5rem;'>", unsafe_allow_html=True)
        if st.button(
            "Sign In to Application",
            use_container_width=True,
            type="primary",
        ):
            _attempt_login(username.strip(), password.strip())
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown(
            """
            <p style='text-align:center; font-size:11px;
            color:#78716C; margin-top:1.5rem; font-family:"Inter",sans-serif; font-weight:500;'>
            Session locks automatically after 60 seconds of complete idle timeout.
            </p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def _attempt_login(username: str, password: str):
    if not username or not password:
        st.error("Enter both username and password.")
        return

    creds = _load_credentials()

    if not creds:
        st.error("No credentials configured. Add AUTH_USERNAME and AUTH_PASSWORD to your .env file.")
        return

    entered_hash = _hash_password(password)

    if creds.get(username.lower()) == entered_hash:
        st.session_state["authenticated"] = True
        st.session_state["auth_username"] = username.lower()
        st.session_state["last_active"] = time.time()
        st.session_state["lock_message"] = ""
        st.rerun()

    st.error("Incorrect username or password.")


def logout():
    st.session_state["authenticated"] = False
    st.session_state["auth_username"] = ""
    st.session_state["chat_history"] = []
    st.session_state["last_chunks"] = []
    st.session_state["lock_message"] = ""
    st.rerun()


def require_auth():
    _init_auth_state()
    check_timeout()

    if not st.session_state["authenticated"]:
        render_login_page()
        st.stop()

    return True