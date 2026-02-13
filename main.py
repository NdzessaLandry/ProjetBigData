import streamlit as st
from modules.summarization import load_t5_model, load_textrank_summarizer, summarize_with_t5, summarize_with_textrank
from modules.qa_utils import load_qa_pipeline
from modules.file_utils import extract_text_from_file
from modules.ui.settings import load_sidebar_config
from modules.ui.upload import get_input_text
from modules.ui.header import show_header
from modules.ui.results import show_results
from modules.ui.features import show_features
import warnings
import PyPDF2
from docx import Document
from io import BytesIO
from fpdf import FPDF
import qrcode
import urllib.parse
import difflib
import streamlit.components.v1 as components
from sumy.parsers.plaintext import PlaintextParser
from sumy.nlp.tokenizers import Tokenizer

# --- Configuration de la Page ---
st.set_page_config(
    page_title="Résumé de Texte Automatique",
    page_icon="✍️",
    layout="wide"
)

# Affichage de l’en-tête
show_header()

model_choice, min_len, max_len, length_penalty, num_beams, temperature, num_sentences, summarization_method = load_sidebar_config()

# Chargement initial des modèles avec un message d'attente.
with st.spinner("Chargement des modèles en cours... Cela peut prendre un moment."):
    t5_model, t5_tokenizer = load_t5_model(model_choice)
    textrank_summarizer = load_textrank_summarizer()
    qa_pipeline = load_qa_pipeline()

input_text = get_input_text()

## Génération et affichage du résumé
if st.button("Générer le Résumé", key="generate_btn", help="Cliquez pour résumer") and input_text:
    # Calcul du résumé selon la méthode
    if summarization_method == "Méthode Abstractive (T5)":
        summary_result = summarize_with_t5(input_text, t5_model, t5_tokenizer, min_len, max_len, length_penalty, num_beams, temperature)
    else:
        summary_result = summarize_with_textrank(input_text, textrank_summarizer, num_sentences)
    st.session_state['summary_result'] = summary_result
    st.session_state['input_text'] = input_text
    st.session_state['summarization_method'] = summarization_method

# Utiliser les valeurs stockées pour l’affichage
if 'summary_result' in st.session_state:
    show_results(
        st.session_state['summary_result'],
        st.session_state['input_text'],
        st.session_state['summarization_method']
    )
    show_features(
        st.session_state['input_text'],
        st.session_state['summary_result'],
        st.session_state['summarization_method'],
        t5_model, t5_tokenizer,
        textrank_summarizer,
        qa_pipeline,
        min_len, max_len,
        length_penalty, num_beams,
        temperature, num_sentences
    )