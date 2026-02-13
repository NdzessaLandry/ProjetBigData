import streamlit as st
from transformers import pipeline

@st.cache_resource
def load_qa_pipeline():
    return pipeline(
        "question-answering",
        model="illuin/camembert-base-fquad",
        tokenizer="illuin/camembert-base-fquad"
    ) 