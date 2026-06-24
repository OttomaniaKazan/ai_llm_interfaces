from services.app_exceptions import EmptyInputError, InputTooLongError

def validate_user_input(text: str, max_length: int = 1000) -> str:
    """ Валидация пользовательского ввода """
    cleaned_text: str = text.strip()

    if not cleaned_text:
        raise EmptyInputError()
    
    if len(cleaned_text) > max_length:
        raise InputTooLongError(max_length, len(cleaned_text))
    
    return cleaned_text