import pytest

from clients.auth.auth_client import AuthenticationClient, get_authentication_client


@pytest.fixture
def auth_client() -> AuthenticationClient:
    return get_authentication_client()