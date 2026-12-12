import pytest


@pytest.fixture
def correct_password() -> str:
    """Фиктивные данные для тестов с моками, без доступа к серверу."""
    return "somePassword"
