import os
import streamlit as st
import requests
import re

BACKEND_BASE_URL = os.environ.get("BACKEND_BASE_URL", "http://localhost:8000")


def is_valid_email(email: str) -> bool:
    """Basic email validation using a regex. Not exhaustive but sufficient for client-side checks."""
    if not email or not isinstance(email, str):
        return False
    # simple RFC 5322-ish regex (sufficient for client-side validation)
    pattern = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$")
    return bool(pattern.match(email))


def _post(path: str, json: dict):
    url = f"{BACKEND_BASE_URL.rstrip('/')}{path}"
    try:
        resp = requests.post(url, json=json, timeout=10)
        resp.raise_for_status()
        return resp.json()
    except requests.RequestException as exc:
        st.error(f"Network error: {exc}")
        return None


def login_page(on_login=None):
    """Render a login page that uses the backend auth endpoints.

    Flow:
    - User submits email to `/auth/login` which sends a magic link to email.
      In DEMO mode the backend returns a token in the response which we show
      to the user so they can paste it in the verify form.
    - User pastes token into the verify form which POSTs to `/auth/verify` and
      receives an access_token which we store in `st.session_state['access_token']`.
    """
    st.header("Sign in")

    with st.form(key="email_form"):
        email = st.text_input("Email")
        send = st.form_submit_button("Send login link")

    demo_token = None
    if send:
        if not email:
            st.error("Please enter your email address.")
            return False

        if not is_valid_email(email):
            st.error("Please enter a valid email address.")
            return False

        result = _post("/auth/login", {"email": email})
        if not result:
            return False

        # Backend returns token in demo mode. If present, automatically verify it
        demo_token = result.get("token")
        st.success(result.get("message", "Login requested. Check your email."))
        if demo_token:
            # Try to auto-verify the returned token so the user doesn't need to paste it
            verify_result = _post("/auth/verify", {"token": demo_token})
            if verify_result and verify_result.get("access_token"):
                access_token = verify_result.get("access_token")
                st.session_state["access_token"] = access_token
                st.session_state.setdefault("user", {})["username"] = email or "(unknown)"
                st.success("Signed in (demo token auto-verified)")
                if callable(on_login):
                    on_login(email)
                # Short-circuit returning True to indicate successful sign-in
                return True
            else:
                # Fallback to showing the demo token so the user can paste it
                st.info("Demo token (paste into the Verify box):")
                st.code(demo_token)

    st.markdown("---")
    st.subheader("Verify token")
    with st.form(key="verify_form"):
        token = st.text_input("Token")
        verify = st.form_submit_button("Verify and Sign in")

    if verify:
        if not token:
            st.error("Please paste the token you received in email (or demo token).")
            return False

        result = _post("/auth/verify", {"token": token})
        if not result:
            return False

        access_token = result.get("access_token")
        if not access_token:
            st.error("Login failed: no access token received")
            return False

        # Store token and a simple user placeholder in session state
        st.session_state["access_token"] = access_token
        st.session_state.setdefault("user", {})["username"] = email or "(unknown)"
        st.success("Signed in")

        if callable(on_login):
            on_login(email)

        return True

    return False
