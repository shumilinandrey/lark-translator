
import math
from copy import deepcopy
from pathlib import Path
from operator import add, sub

from lark import Lark
from lark.exceptions import UnexpectedInput


GRAMMAR = Path(__file__).with_name('grammar.lark')
PARSER = Lark.open(str(GRAMMAR), parser='lalr', propagate_positions=True)

ConfigError = ValueError

OPERATIONS = {
    'add': add,
    'sub': sub,
    'power': math.pow,
    'absolute': abs,
}


def error_at(position, message):
    """Создать ошибку с координатами."""
    return ConfigError(f'{position.line}:{position.column}: {message}')


def checked_number(value, position):
    """Проверить конечность числа."""
    if not math.isfinite(value):
        raise error_at(position, 'Число вне допустимого диапазона')
    return value


def calculate(node, constants):
    """Вычислить арифметическую операцию."""
    args = [evaluate(child, constants) for child in node.children]
    if any(not isinstance(arg, float) for arg in args):
        raise error_at(node.meta, 'Операция требует числовые аргументы')
    try:
        result = OPERATIONS[node.data](*args)
    except (ArithmeticError, ValueError) as error:
        raise error_at(node.meta, f'Ошибка вычисления: {error}') from error
    return checked_number(result, node.meta)


def definition(node, constants):
    """Сохранить объявленную константу."""
    name, value = node.children
    result = evaluate(value, constants)
    if name in constants:
        raise error_at(name, 'Повторное объявление константы')
    constants[name] = result


def dictionary(node, constants):
    """Собрать словарь из пар ключ — значение."""
    result = {}
    for pair in node.children:
        name, value = pair.children
        item = evaluate(value, constants)
        if name in result:
            raise error_at(name, 'Повторный ключ словаря')
        result[str(name)] = item
    return result


def constant(node, constants):
    """Получить значение ранее объявленной константы."""
    name, = node.children
    if name not in constants:
        raise error_at(name, f'Неизвестная константа {name!r}')
    return constants[name]


def evaluate(node, constants):
    """Рекурсивно вычислить значение узла дерева Lark."""
    rule = node.data
    if rule == 'number':
        token, = node.children
        return checked_number(float(token), token)
    if rule == 'dictionary':
        return dictionary(node, constants)
    if rule == 'constant':
        return constant(node, constants)
    if rule == 'substitution':
        return deepcopy(evaluate(node.children[0], constants))
    return calculate(node, constants)


def translate(text):
    """Разобрать текст и вернуть корневой словарь Python."""
    try:
        tree = PARSER.parse(text)
    except UnexpectedInput as error:
        context = error.get_context(text).strip()
        raise error_at(error, f'Синтаксическая ошибка\n{context}') from error
    constants = {}
    for node in tree.children[:-1]:
        definition(node, constants)
    return dictionary(tree.children[-1], constants)
