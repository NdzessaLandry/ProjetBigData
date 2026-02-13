import streamlit as st
from modules.summarization import summarize_with_t5, summarize_with_textrank
from modules.qa_utils import load_qa_pipeline
import difflib
import streamlit.components.v1 as components
from sumy.parsers.plaintext import PlaintextParser
from sumy.nlp.tokenizers import Tokenizer
from textstat import flesch_reading_ease, flesch_kincaid_grade, lix
import yake
from wordcloud import WordCloud
from io import BytesIO
from fpdf import FPDF
from docx import Document
import qrcode
import urllib.parse

def show_features(input_text, summary_result, summarization_method, t5_model, t5_tokenizer, textrank_summarizer, qa_pipeline, min_len, max_len, length_penalty, num_beams, temperature, num_sentences):
    with st.expander("💬 Posez une question"):
        question = st.text_input("Votre question", key="qa_input")
        if st.button("Poser la question", key="qa_button"):
            if question:
                answer = qa_pipeline(question=question, context=input_text)
                st.write(f"Réponse: {answer['answer']} (score: {answer['score']:.2f})")
            else:
                st.warning("Veuillez saisir une question.")

    if summarization_method == "Méthode Abstractive (T5)":
        if st.checkbox("Afficher la vue comparée (avant/après)", key="compare_abs"):
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("Texte original")
                st.text_area("", input_text, height=200, disabled=True)
            with col2:
                st.subheader("Résumé")
                st.text_area("", summary_result, height=200, disabled=True)
            diff_html = difflib.HtmlDiff().make_table(input_text.splitlines(), summary_result.splitlines(), context=True, numlines=1)
            st.subheader("Différences")
            components.html(diff_html, height=400, scrolling=True)
    else:
        if st.checkbox("Afficher la vue comparée (extraction)", key="compare_ext"):
            try:
                parser = PlaintextParser.from_string(input_text, Tokenizer("french"))
            except LookupError:
                parser = PlaintextParser.from_string(input_text, Tokenizer("english"))
            sentences = textrank_summarizer(parser.document, num_sentences)
            highlighted = input_text
            for sent in sentences:
                highlighted = highlighted.replace(str(sent), f"<mark>{sent}</mark>")
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("Texte original (phrases extraites)")
                st.markdown(highlighted, unsafe_allow_html=True)
            with col2:
                st.subheader("Résumé")
                st.markdown(summary_result)

    with st.expander("🔍 Analyse avancée"):
        original_words = len(input_text.split())
        summary_words = len(summary_result.split())
        compression_rate = summary_words / original_words * 100 if original_words else 0
        read_time = original_words / 200 if original_words else 0
        st.write(f"Nombre de mots original: {original_words}")
        st.write(f"Nombre de mots résumé: {summary_words}")
        st.write(f"Taux de compression: {compression_rate:.1f}%")
        st.write(f"Temps de lecture estimé: {read_time:.1f} min")
        st.write(f"Flesch Reading Ease: {flesch_reading_ease(input_text):.1f}")
        st.write(f"Flesch–Kincaid Grade: {flesch_kincaid_grade(input_text):.1f}")
        st.write(f"LIX: {lix(input_text):.1f}")
        kw_extractor = yake.KeywordExtractor(lan="fr", n=1, top=10)
        keywords = kw_extractor.extract_keywords(input_text)
        st.write("Mots-clés:", ", ".join([kw for kw, score in keywords]))
        wc = WordCloud(width=400, height=200, background_color='white').generate(input_text)
        st.image(wc.to_array(), caption="Nuage de mots")

    with st.expander("📤 Exporter / Partager"):
        st.download_button(label="Télécharger TXT", data=summary_result, file_name="resume.txt", mime="text/plain")
        pdf_buffer = BytesIO()
        pdf = FPDF()
        pdf.add_page()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.set_font("Arial", size=12)
        for line in summary_result.split("\n"):
            pdf.multi_cell(0, 10, txt=line)
        pdf_buffer.write(pdf.output(dest="S").encode("latin-1"))
        pdf_buffer.seek(0)
        st.download_button(label="Télécharger PDF", data=pdf_buffer, file_name="resume.pdf", mime="application/pdf")
        docx_buffer = BytesIO()
        docx_doc = Document()
        docx_doc.add_paragraph(summary_result)
        docx_doc.save(docx_buffer)
        docx_buffer.seek(0)
        st.download_button(label="Télécharger DOCX", data=docx_buffer, file_name="resume.docx", mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document")
        qr = qrcode.QRCode(box_size=4, border=2)
        qr.add_data(summary_result)
        qr.make(fit=True)
        img = qr.make_image(fill_color="black", back_color="white")
        qr_buffer = BytesIO()
        img.save(qr_buffer, format="PNG")
        qr_buffer.seek(0)
        st.image(qr_buffer, caption="QR Code du résumé")
        st.download_button(label="Télécharger QR Code", data=qr_buffer, file_name="qr_resume.png", mime="image/png") 