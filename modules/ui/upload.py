import streamlit as st
from modules.file_utils import extract_text_from_file

def get_input_text():
    st.header("Texte à Résumer")
    st.markdown("<p style='color: #666;'>📄 Collez votre texte ou uploadez un fichier</p>", unsafe_allow_html=True)
    uploaded_file = st.file_uploader("Ou téléverser un document (PDF, DOCX, TXT)", type=["pdf","docx","txt"])
    raw_text = None
    if uploaded_file is not None:
        try:
            raw_text = extract_text_from_file(uploaded_file)
        except Exception as e:
            st.error(f"Erreur lors de l'extraction du fichier: {e}")
        else:
            st.success("Texte extrait avec succès depuis le fichier.")
    if raw_text:
        return st.text_area("Texte à Résumer", raw_text, height=300)
    else:
        return st.text_area("Collez votre article ici :", height=300, placeholder="Entrez le texte que vous souhaitez résumer…") 