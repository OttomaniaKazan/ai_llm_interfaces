import re

from services.app_exceptions import EmptyInputError, InputTooLongError

def validate_user_input(text: str, max_length: int = 1000) -> str:
    """ Валидация пользовательского ввода """
    cleaned_text: str = text.strip()

    if not cleaned_text:
        raise EmptyInputError()
    
    if len(cleaned_text) > max_length:
        raise InputTooLongError(max_length, len(cleaned_text))
    
    return cleaned_text

def format_prompt(validated_text: str, persons: str, output_format: str) -> str:
    """ Формирование промта к ИИ на основе ввода пользователя """

    if output_format == "Список продуктов":
        output: str = "Каждый ингредиент и его количество выводи с новой строки в виде маркированного списка."
    else:
        output: str = "Каждый ингредиент и его количество выводи построчно в виде маркированного списка и добавь короткие шаги приготовления (5-8 шагов)."

    prompt: str = f"Напиши список ингредиентов по запросу: {validated_text}.\nРассчитай количество ингредиентов на {persons} персон.\n{output}"

    return prompt

def post_process(result: str) -> str:
    """ Постобработка ответа """

    processed_text: str = result.strip()

    processed_text: str = re.sub(r'\n{3,}', '\n\n', processed_text)

    lines = processed_text.split('\n')
    lines = [line.strip() for line in lines]
    processed_text = '\n'.join(lines)

    if not processed_text:
        return str("Вы ввели некорректный запрос, попробуйте ввести новый")
    
    return processed_text
    
