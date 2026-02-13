import streamlit as st
from transformers import T5ForConditionalGeneration, T5Tokenizer
import spacy
import nltk
from sumy.parsers.plaintext import PlaintextParser
from sumy.nlp.tokenizers import Tokenizer
from sumy.summarizers.text_rank import TextRankSummarizer

@st.cache_resource
def load_t5_model(model_name):
    model = T5ForConditionalGeneration.from_pretrained(model_name)
    tokenizer = T5Tokenizer.from_pretrained(model_name)
    return model, tokenizer

def summarize_with_t5(text_to_summarize, model, tokenizer, min_len, max_len, length_penalty, num_beams, temperature):
    input_text = "summarize: " + text_to_summarize
    inputs = tokenizer.encode(input_text, return_tensors="pt", max_length=1024, truncation=True)
    summary_ids = model.generate(
        inputs,
        max_length=max_len,
        min_length=min_len,
        length_penalty=length_penalty,
        num_beams=num_beams,
        early_stopping=True,
        temperature=temperature
    )
    summary = tokenizer.decode(summary_ids[0], skip_special_tokens=True)
    return summary

@st.cache_resource
def load_textrank_summarizer():
    try:
        spacy.load("fr_core_news_sm")
    except IOError:
        spacy.cli.download("fr_core_news_sm")
    nltk.download("punkt", quiet=True)
    try:
        nltk.download("punkt_tab", quiet=True)
    except Exception:
        pass
    return TextRankSummarizer()

def summarize_with_textrank(text_to_summarize, summarizer, num_sentences=3):
    try:
        parser = PlaintextParser.from_string(text_to_summarize, Tokenizer("french"))
    except LookupError:
        parser = PlaintextParser.from_string(text_to_summarize, Tokenizer("english"))
    summary_sentences = summarizer(parser.document, num_sentences)
    return " ".join([str(sentence) for sentence in summary_sentences]) 