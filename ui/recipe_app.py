import logging
import streamlit as st

from llm.ai_request import call_llm
from services.app_exceptions import EmptyInputError, InputTooLongError
from services.handlers import format_prompt, post_process, validate_user_input

from services.logging_config import setup_logging

setup_logging()

MAX_CHARS = 1000

logger: logging.Logger = logging.getLogger("recipe_app")

st.title("Список покупок к блюду")

text: str = st.text_area("Введите название блюда", max_chars=MAX_CHARS)
# st.caption(f"{len(text)} / {MAX_CHARS} символов")
persons: str = st.selectbox("Количество персон", ["1", "2", "4", "6"])
output_format: str = st.selectbox("Как вывести ответ?", ["Список продуктов", "Список + инструкция"])

if st.button("Найти рецепт"):

    # 1. Верификация ввода
    try:
        validated_text: str = validate_user_input(text)
    except EmptyInputError as e:
        logger.warning(str(e))
        st.error("Пожалуйста введите текст для запроса")
        st.stop()
    except InputTooLongError as e:
        logger.warning(str(e))
        st.error("Слишком длинный текст, попробуйте задать более короткий вопрос")
        st.stop()

    # 2. Форматирование промта
    prompt: str = format_prompt(validated_text, persons, output_format)

    # 3. Вызов llm
    result = None
    with st.spinner("Готовим блюдо..."):
        try:
            result = call_llm(prompt)
        except RuntimeError as e:
            st.error(str(e))
            logger.error(f"Ошибка при обращении к LLM: {e}")
        except Exception as e:
            st.error("Непредвиденная ошибка, попробуйте обратиться позже")
            logger.error(f"Непредвиденная ошибка: {e}")

    # 4. Постобработка и вывод ответа
    if result:
        st.success("Ответ получен")
        answer = post_process(result)
        st.markdown(answer)