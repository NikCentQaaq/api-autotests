from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class ValidationErrorSchema(BaseModel):
    """
    Модель, описывающая структуру ошибки валидации Запроса API.
    """
    model_config = ConfigDict(validate_by_name=True, validate_by_alias=True)

    type: str
    input: Any
    context: dict[str, Any] | None = Field(default=None, alias="ctx")
    message: str = Field(alias="msg")
    location: list[str] = Field(alias="loc")


class ValidationErrorResponseSchema(BaseModel):
    """
    Модель, описывающая структуру ответа API с ошибкой валидации запроса.
    """
    model_config = ConfigDict(validate_by_name=True, validate_by_alias=True)

    details: list[ValidationErrorSchema] = Field(alias="detail")





class ErrorResponseSchema(BaseModel):
    """
    Модель для описания внутренней ошибки приложения
    """

    model_config = ConfigDict(validate_by_name=True, validate_by_alias=True)

    details: str = Field(alias="detail")
