"""Streamlit session gate. No anonymous mode or default credentials."""
import sqlite3
import streamlit as st
import security

def gate():
    store=security.AuthStore()
    token=st.session_state.get("_grc_session")
    if token:
        try:
            principal=store.principal(token)
        except (security.AccessDenied,sqlite3.Error,OSError):
            st.session_state.clear()
        else:
            st.sidebar.caption("User: "+principal["username"]+" | "+principal["role"])
            if st.sidebar.button("Sign out",key="_grc_logout"):
                try:
                    store.logout(token)
                except (sqlite3.Error,OSError,security.AccessDenied):
                    st.error("Session revocation could not be confirmed. Close the window and contact the local operator.")
                    st.stop()
                st.session_state.clear()
                st.rerun()
            return store,token,principal
    st.title("GRC Compliance Intelligence — Local Sign-in")
    if not store.path.is_file():
        st.warning("Authentication not provisioned. Create an account using the CLI in docs/SECURITY.md.")
        st.stop()
    with st.form("_grc_login",clear_on_submit=True):
        username=st.text_input("Username",max_chars=64)
        password=st.text_input("Password",type="password",max_chars=128)
        submitted=st.form_submit_button("Sign in")
    if submitted:
        try:
            token=store.login(username,password)
        except (sqlite3.Error,OSError,security.AccessDenied):
            token=None
        if token:
            st.session_state.clear()
            st.session_state["_grc_session"]=token
            st.rerun()
        st.error("Sign-in denied or rate limit reached. Check credentials and try again later.")
    st.stop()
