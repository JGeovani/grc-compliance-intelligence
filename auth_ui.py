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
            st.sidebar.caption("Usuário: "+principal["username"]+" | "+principal["role"])
            if st.sidebar.button("Sair",key="_grc_logout"):
                try:
                    store.logout(token)
                except (sqlite3.Error,OSError,security.AccessDenied):
                    st.error("Não foi possível confirmar a revogação da sessão. Feche a janela e contate o operador local.")
                    st.stop()
                st.session_state.clear()
                st.rerun()
            return store,token,principal
    st.title("GRC Compliance Intelligence — acesso local")
    if not store.path.is_file():
        st.warning("Autenticação não provisionada. Crie uma conta pelo CLI indicado em docs/SECURITY.md.")
        st.stop()
    with st.form("_grc_login",clear_on_submit=True):
        username=st.text_input("Usuário",max_chars=64)
        password=st.text_input("Senha",type="password",max_chars=128)
        submitted=st.form_submit_button("Entrar")
    if submitted:
        try:
            token=store.login(username,password)
        except (sqlite3.Error,OSError,security.AccessDenied):
            token=None
        if token:
            st.session_state.clear()
            st.session_state["_grc_session"]=token
            st.rerun()
        st.error("Acesso não autorizado ou limite de tentativas. Confira as credenciais e tente mais tarde.")
    st.stop()
