import pytest
from pydantic import BaseModel

from clients.exersises.exersises_client import get_exercises_client, ExercisesClient
from clients.exersises.exersises_schema import CreateExerciseResponseSchema, CreateExerciseRequestSchema
from fixtures.courses import CourseFixture
from fixtures.users import UsersFixture


class ExerciseFixture(BaseModel):
    request: CreateExerciseRequestSchema
    response: CreateExerciseResponseSchema



@pytest.fixture
def exercises_client(function_user: UsersFixture) -> ExercisesClient:
    return get_exercises_client(function_user.authentication_user)


@pytest.fixture
def function_exercise(
        exercises_client: ExercisesClient,
        function_course: CourseFixture
) -> ExerciseFixture:

    request = CreateExerciseRequestSchema(course_id=function_course.response.course.id)
    response = exercises_client.create_exercise(request)

    return ExerciseFixture(request=request, response=response)