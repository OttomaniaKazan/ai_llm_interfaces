import streamlit as st

from llm.ai_request import call_llm


st.title("Список покупок к блюду")

text: str = st.text_area("Введите название блюда")
persones: str = st.selectbox("Количество персон", ["1", "2", "4", "6"])
output_format: str = st.selectbox("Как вывести ответ?", ["Список продуктов", "Список + инструкция"])

if st.button("Найти рецепт"):
    with st.spinner("Готовим блюдо..."):
        result: str = call_llm(text, persones, output_format)
    st.write(result)