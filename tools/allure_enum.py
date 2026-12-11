from enum import StrEnum


class AllureEpic(StrEnum):
    LMS = "Сервис управления обучением"



class AllureFeature(StrEnum):
    USERS = "Пользователи"
    FILES = "Файлы"
    COURSES = "Курсы"
    EXERCISES = "Упражнения"
    AUTHENTICATION = "Аутентификация"


class AllureStory(StrEnum):
    LOGIN = "Авторизация"

    GET_ENTITY = "Получение сущности"
    GET_ENTITIES = "Получение списка сущностей"
    CREATE_ENTITY = "Создание сущности"
    UPDATE_ENTITY = "Обновление сущности"
    DELETE_ENTITY = "Удаление сущности"
    VALIDATE_ENTITY = "Проверка сущности"

