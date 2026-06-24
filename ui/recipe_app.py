import logging

from llm.ai_request import call_llm
from services.app_exceptions import EmptyInputError, InputTooLongError
from services.handlers import format_promt, validate_user_input
from pathlib import Path

def _setup_logging() -> None:
    """Настройка логирования для Streamlit приложения."""
    log_path: Path = Path(__file__).parent.parent / "app.log"

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)
    root_logger.handlers.clear()

    formatter = logging.Formatter(
        "%(name)s %(asctime)s %(levelname)s %(message)s"
    )

    file_handler = logging.FileHandler(str(log_path), mode="a", encoding="utf-8")
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)
    root_logger.addHandler(file_handler)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    root_logger.addHandler(console_handler)

if __name__ == "__main__":
    _setup_logging()

    import streamlit as st  # noqa: E402

    MAX_CHARS = 1000

    logger: logging.Logger = logging.getLogger("recipe_app")

    st.title("Список покупок к блюду")

    text: str = st.text_area("Введите название блюда", max_chars=MAX_CHARS)
    # st.caption(f"{len(text)} / {MAX_CHARS} символов")
    persones: str = st.selectbox("Количество персон", ["1", "2", "4", "6"])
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
        promt: str = format_promt(validated_text, persones, output_format)

        # 3. Вызов llm
        with st.spinner("Готовим блюдо..."):
            result: str = call_llm(promt, persones, output_format)

        # 4. Постобработка ответа
        

        st.write(result)