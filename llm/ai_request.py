import streamlit as st


@st.cache_data(ttl=3600)
def call_llm(promt: str, persones: str, output_format: str) -> str:
    pass