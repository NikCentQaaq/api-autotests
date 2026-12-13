from typing import Any, Sized
import allure
from tools.logger import get_logger


logger = get_logger("BASE_ASSERTION")


@allure.step("Проверка: статус-код ответа равен {expected}")
def assert_status_code(actual: int, expected: int):
    """
    Проверяет, что фактический статус-код ответа соответствует ожидаемому.

    :param actual: Фактический статус-код ответа.
    :param expected: Ожидаемый статус-код.
    :raises AssertionError: Если статус-коды не совпадают.
    """

    logger.info(f"Проверка: статус-код ответа. Ожидаемый: {expected}")

    assert actual == expected, (
        f"Некорректный статус-код ответа. "
        f"Ожидаемый: {expected}. "
        f"Фактический: {actual}"
    )


@allure.step("Проверка: значение «{name}» равно {expected}")
def assert_equal(actual: Any, expected: Any, name: str):
    """
    Проверяет, что фактическое значение равно ожидаемому.

    :param name: Название проверяемого значения.
    :param actual: Фактическое значение.
    :param expected: Ожидаемое значение.
    :raises AssertionError: Если значения не совпадают.
    """

    logger.info(f'Проверка: значение "{name}". Ожидаемое: {expected}')

    assert actual == expected, (
        f'Некорректное значение "{name}". '
        f"Ожидаемое: {expected}. "
        f"Фактическое: {actual}"
    )


@allure.step("Проверка: значение «{name}» истинно")
def assert_is_true(actual: Any, name: str):
    """
    Проверяет, что фактическое значение является истинным.

    :param name: Название проверяемого значения.
    :param actual: Фактическое значение.
    :raises AssertionError: Если значение ложно.
    """

    logger.info(f'Проверка: истинность значения "{name}"')

    assert actual, (
        f'Некорректное значение "{name}". '
        f"Ожидалось истинное значение (True), фактическое: {actual}"
    )







def assert_length(actual: Sized, expected: Sized, name: str):
    """
    Проверяет, что ДЛИНЫ двух объектов совпадают.

    :param name: Название проверяемого объекта.
    :param actual: Фактический объект.
    :param expected: Ожидаемый объект.
    :raises AssertionError: Если длины не совпадают.
    """

    with allure.step(f'Проверка, что длина {name} равна {len(expected)}'):
        logger.info(f'Проверка, что длина {name} равна {len(expected)}')

        assert len(actual) == len(expected), (
            f'Некорректная длина объекта: "{name}" '
            f'Ожидаемая длина: {len(expected)} '
            f'Фактическая длина: {len(actual)}'
        )




