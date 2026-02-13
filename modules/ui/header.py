import streamlit as st

def show_header():
    st.markdown("""
    <div style="text-align:center; padding:40px 0; background-color:#2c5aa0; color:white; border-radius:10px;">
        <h1 style="margin:0;">✍️ Résumé de Texte Automatique</h1>
        <p style="margin:5px 0 0;">Un outil intelligent pour synthétiser vos contenus en français.</p>
    </div>
    """, unsafe_allow_html=True) 