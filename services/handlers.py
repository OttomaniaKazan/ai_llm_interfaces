from services.app_exceptions import EmptyInputError, InputTooLongError

def validate_user_input(text: str, max_length: int = 1000) -> str:
    """ Валидация пользовательского ввода """
    cleaned_text: str = text.strip()

    if not cleaned_text:
        raise EmptyInputError()
    
    if len(cleaned_text) > max_length:
        raise InputTooLongError(max_length, len(cleaned_text))
    
    return cleaned_text

def format_promt(validated_text: str, persons: str, output_format: str) -> str:
    """ Формирование промта к ИИ на основе ввода пользователя """

    if output_format == "Список продуктов":
        output: str = "Каждый ингридиент и его количество выводи по строчно"
    else:
        output: str = "Каждый ингридиент и его количество выводи по строчно и добавь короткие шаги приготовления(5-8 шагов)"

    promt: str = f"Напиши список ингридиентов по запросу {validated_text}.\nРассчитай количество ингридиентов на {persons} персон.\n{output}"

    return promt