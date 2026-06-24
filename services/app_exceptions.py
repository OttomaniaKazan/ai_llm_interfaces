class InputValidationError(Exception):
    pass

class EmptyInputError(InputValidationError):
    """ Ошибка - пустой ввод """
    def __init__(self, message="Поле ввода не может быть пустым") -> None:
        super().__init__(message)

class InputTooLongError(InputValidationError):
    """ Ошибка - слишком длинный ввод """
    def __init__(self, max_length: int, msg_length: int) -> None:
        self.max_length: int = max_length
        self.msg_length: int = msg_length
        message: str = f"Превышен лимит символов: введено {msg_length}, максимум {max_length}"
        super().__init__(message)