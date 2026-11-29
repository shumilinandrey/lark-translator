
import pytest

from src.translator import translate, ConfigError


def test_numbers():
    """Проверка чисел."""
    assert translate("{ a = 2e3 }") == {"a": 2000}
    assert translate("{ a = -2.5E2 }") == {"a": -250}
    assert translate("{ a = +1e-2 }") == {"a": 0.01}


def test_names():
    """Проверка имён."""
    assert translate("{ _maxSpeed = 1e2 }") == {"_maxSpeed": 100}


def test_comment():
    """Проверка многострочного комментария."""
    text = """
    <#
    Какой-то комментарий
    Вторая строка
    #>
    { a = 1e2 }
    """
    assert translate(text) == {"a": 100}


def test_dictionary():
    """Проверка словаря."""
    assert translate("{ a = 1e2 b = 2e2 }") == {
        "a": 100, "b": 200
    }


def test_empty_dictionary():
    """Проверка пустого словаря."""
    assert translate("{}") == {}


def test_nested_dictionary():
    """Проверка вложенных словарей."""
    assert translate("{ a = { b = { c = 1e2 } } }") == {
        "a": {"b": {"c": 100}}
    }


def test_constant():
    """Проверка объявления константы."""
    text = "(define a 1e2) { b = $[a] }"
    assert translate(text) == {"b": 100}


def test_dictionary_constant():
    """Проверка константы-словаря."""
    text = "(define a { x = 1e2 }) { b = $[a] }"
    assert translate(text) == {"b": {"x": 100}}


def test_add():
    """Проверка сложения."""
    assert translate("{ a = $[2 + 3] }") == {"a": 5}


def test_sub():
    """Проверка вычитания."""
    assert translate("{ a = $[10 - 3] }") == {"a": 7}


def test_pow():
    """Проверка возведения в степень."""
    assert translate("{ a = $[pow(2, 3)] }") == {"a": 8}


def test_abs():
    """Проверка модуля."""
    assert translate("{ a = $[abs(-5)] }") == {"a": 5}


def test_nested_expression():
    """Проверка вложенных выражений."""
    text = "{ a = $[abs(pow(2, 3) - 10)] }"
    assert translate(text) == {"a": 2}


def test_parentheses():
    """Проверка скобок в выражении."""
    assert translate("{ a = $[10 - (3 + 2)] }") == {"a": 5}


def test_nested_config():
    """Проверка совместной работы конструкций."""
    text = """
    (define base 2e1)
    (define size $[base + 5])
    {
        server = {
            <# Настройки сервера #>
            port = $[size - 10]
        }
    }
    """
    assert translate(text) == {"server": {"port": 15}}


def test_syntax_error():
    """Проверка синтаксической ошибки."""
    with pytest.raises(ConfigError):
        translate("{ a 1e2 }")


def test_invalid_number():
    """Проверка неправильного числа."""
    with pytest.raises(ConfigError):
        translate("{ a = 100 }")


def test_invalid_name():
    """Проверка неправильного имени."""
    with pytest.raises(ConfigError):
        translate("{ a1 = 1e2 }")


def test_unclosed_dictionary():
    """Проверка незакрытого словаря."""
    with pytest.raises(ConfigError):
        translate("{ a = 1e2")


def test_unclosed_comment():
    """Проверка незакрытого комментария."""
    with pytest.raises(ConfigError):
        translate("<# comment { a = 1e2 }")


def test_unknown_constant():
    """Проверка неизвестной константы."""
    with pytest.raises(ConfigError):
        translate("{ a = $[unknown] }")


def test_duplicate_key():
    """Проверка повторного ключа."""
    with pytest.raises(ConfigError):
        translate("{ a = 1e2 a = 2e2 }")


def test_duplicate_constant():
    """Проверка повторной константы."""
    with pytest.raises(ConfigError):
        translate("(define a 1e2) (define a 2e2) {}")


def test_invalid_operation():
    """Проверка недопустимой операции."""
    with pytest.raises(ConfigError):
        translate("{ a = $[2 * 3] }")