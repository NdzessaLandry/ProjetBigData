import streamlit as st
import difflib
import streamlit.components.v1 as components

def show_results(summary, input_text, method):
    # Affichage du titre
    st.header("📝 Résultats")
    # Carte de résumé
    st.markdown(f"""
    <div style="background-color:#FFFFFF; padding:20px; border-radius:10px; box-shadow:0 2px 4px rgba(0,0,0,0.1);">
        <h3 style="margin-top:0;">{'Résumé Abstractif (T5)' if method=='Méthode Abstractive (T5)' else 'Résumé Extractif (TextRank)'}</h3>
        <p>{summary}</p>
    </div>
    """, unsafe_allow_html=True) 