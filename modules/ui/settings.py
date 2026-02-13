import streamlit as st

def load_sidebar_config():
    st.sidebar.header("Paramètres")
    st.sidebar.markdown("<h3 style='color: #2c5aa0;'>📊 Configuration du Résumé</h3>", unsafe_allow_html=True)
    model_choice = st.sidebar.selectbox(
        "Modèle T5 à utiliser :",
        ("plguillou/t5-base-fr-sum-cnndm", "t5-small", "t5-base", "t5-large")
    )
    min_len = st.sidebar.slider("Longueur minimale (T5)", 10, 100, 50)
    max_len = st.sidebar.slider("Longueur maximale (T5)", 50, 512, 200)
    length_penalty = st.sidebar.slider("Length penalty (T5)", 0.1, 2.0, 1.2, step=0.1)
    num_beams = st.sidebar.slider("Num beams (T5)", 1, 8, 4)
    temperature = st.sidebar.slider("Temperature (T5)", 0.1, 2.0, 1.0, step=0.1)
    num_sentences = st.sidebar.slider("Nombre de phrases (TextRank)", 1, 10, 3)
    summarization_method = st.sidebar.selectbox(
        "Choisissez la méthode de résumé :",
        ("Méthode Abstractive (T5)", "Méthode Extractive (TextRank)")
    )
    return model_choice, min_len, max_len, length_penalty, num_beams, temperature, num_sentences, summarization_method 