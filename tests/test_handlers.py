import pytest

from services.handlers import validate_user_input
from services.app_exceptions import EmptyInputError, InputTooLongError

# --- Успешные сценарии и edge cases ---

def test_valid_input_strips_whitespace():
    """Пробелы по краям должны удаляться, содержимое сохраняется."""
    assert validate_user_input("  hello  ") == "hello"


def test_valid_input_preserves_inner_spaces():
    """Пробелы внутри строки должны сохраняться."""
    assert validate_user_input("hello   world") == "hello   world"


def test_input_exactly_at_limit():
    """Edge case: строка ровно на границе лимита должна проходить."""
    text = "a" * 1000
    assert validate_user_input(text, max_length=1000) == text


def test_input_one_char_below_limit():
    """Edge case: строка на 1 символ меньше лимита."""
    text = "a" * 999
    assert validate_user_input(text, max_length=1000) == text


def test_input_with_custom_max_length():
    """Проверка работы с нестандартным лимитом."""
    assert validate_user_input("abc", max_length=5) == "abc"


@pytest.mark.parametrize("valid_text", [
    "a",
    "12345",
    "Тест с кириллицей",
    "a" * 500,
])
def test_various_valid_inputs(valid_text):
    """Параметризованный тест для разных корректных вариантов."""
    assert validate_user_input(valid_text) == valid_text


# --- Ошибки: пустой ввод ---

@pytest.mark.parametrize("empty_text", [
    "",
    " ",
    "   ",
    "\t",
    "\n",
    " \t \n ",
])
def test_empty_input_raises_error(empty_text):
    """Пустой ввод или только пробелы должны выбрасывать EmptyInputError."""
    with pytest.raises(EmptyInputError):
        validate_user_input(empty_text)


# --- Ошибки: превышение длины ---

def test_input_exceeds_limit_by_one():
    """Edge case: строка на 1 символ больше лимита."""
    with pytest.raises(InputTooLongError) as exc_info:
        validate_user_input("a" * 1001, max_length=1000)
    
    assert exc_info.value.max_length == 1000
    assert exc_info.value.msg_length == 1001


def test_input_significantly_exceeds_limit():
    """Строка значительно длиннее лимита."""
    with pytest.raises(InputTooLongError) as exc_info:
        validate_user_input("x" * 2000, max_length=100)
    
    assert exc_info.value.max_length == 100
    assert exc_info.value.msg_length == 2000


def test_input_too_long_with_custom_limit():
    """Превышение при нестандартном лимите."""
    with pytest.raises(InputTooLongError) as exc_info:
        validate_user_input("12345", max_length=3)
    
    assert exc_info.value.max_length == 3
    assert exc_info.value.msg_length == 5


def test_error_message_contains_lengths():
    """Сообщение об ошибке должно содержать фактическую и максимальную длину."""
    with pytest.raises(InputTooLongError, match=r"150.*100|100.*150"):
        validate_user_input("x" * 150, max_length=100)