import streamlit as st

import auth

st.set_page_config(page_title="Study Notes AI", page_icon="📚", layout="wide")


def main():
    st.title("Study Notes AI 📚")

    st.markdown("Experience AI-powered learning")

    # Simple navigation
    if "access_token" not in st.session_state:
        st.sidebar.title("Welcome to the Future of Learning")
        if st.sidebar.button("Sign in"):
            # show login in main area
            auth.login_page()
        else:
            st.info(
                "You are not signed in. Click 'Sign in' in the sidebar to enjoy the Study Notes AI experience."
            )
    else:
        user = st.session_state.get("user", {})
        st.sidebar.write(f"Signed in as: {user.get('username', '(unknown)')}")
        if st.sidebar.button("Sign out"):
            # remove tokens and user info
            st.session_state.pop("access_token", None)
            st.session_state.pop("user", None)
            st.experimental_rerun()

        st.header("Welcome back")
        if st.button("Congrats!"):
            st.balloons()


if __name__ == "__main__":
    main()
