from unittest.mock import MagicMock, call, create_autospec, patch

import pytest
import requests

from ru.hse.Account import Account
from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationException import OperationException
from ru.hse.OperationResponse import OperationResponse as Response
from ru.hse.client.ApiClient import ApiClient
from ru.hse.client.Client import Client


def test_zero_is_a_valid_session(correct_password):
    auth = create_autospec(IAuthorizationSource)
    auth.register.return_value = Response(Response.SUCCEED, 0)
    auth.logout.return_value = Response(Response.SUCCEED)
    client = Client(auth, create_autospec(IAccountDataSource))

    account = client.register("user", correct_password)
    auth.register.assert_called_once_with("user", f"encoded_{correct_password}")
    assert account.active_session == 0
    assert client.logout(account)
    auth.logout.assert_called_once_with("user", 0)


@pytest.mark.parametrize("body", [None, True, "42", 5.0])
def test_invalid_session_is_not_cached(body, correct_password):
    auth = create_autospec(IAuthorizationSource)
    invalid = Response(Response.SUCCEED, body)
    auth.login.side_effect = [invalid, Response(Response.SUCCEED, 42)]
    client = Client(auth, create_autospec(IAccountDataSource))

    assert client.login("user", correct_password) is None
    (error,) = client.get_account_manager().get_exceptions()
    assert error.response.code == Response.INCORRECT_RESPONSE
    assert error.response.body is invalid
    assert client.login("user", correct_password).active_session == 42


def test_invalid_balance_preserves_original_response():
    account = Account("user")
    data = create_autospec(IAccountDataSource)
    account.init_data_storage(data)
    assert account.get_balance().code == Response.NOT_LOGGED
    data.get_balance.assert_not_called()

    account.active_session = 1
    invalid = Response(Response.SUCCEED, "4.25")
    data.get_balance.return_value = invalid
    result = account.get_balance()
    assert result.code == Response.INCORRECT_RESPONSE
    assert result.body is invalid


@pytest.mark.parametrize("value", [0, -7, -(2**63), 2**63 - 1, 3.5, 0.0, "", "a|b"])
def test_response_round_trip(value):
    original = Response(Response.SUCCEED, value)
    result = Response.from_string(original.to_result_string())
    assert result.code == original.code
    assert type(result.body) is type(value)
    assert result.body == value


def test_java_double_in_nested_response():
    # Ответ ru.hse.OperationResponse(0, 3.5) из HomeTask04Java.jar.
    wire = (
        "0|2|rO0ABXNyABBqYXZhLmxhbmcuRG91YmxlgLPCSilr+wQCAAFEAAV2YWx1ZXhy"
        "ABBqYXZhLmxhbmcuTnVtYmVyhqyVHQuU4IsCAAB4cEAMAAAAAAAA"
    )
    error = OperationException(Response.from_string(f"4|3|{wire}"))
    assert error.response.body.body == 3.5
    assert "SUCCEED[3.5]" in str(error)
    assert error.to_result_string() == f"4|3|{wire}"


@pytest.mark.parametrize("wire", ["-1", "x", "0|1", "0|2|!", "0|2|YQ==", "0|4|x"])
def test_invalid_wire_format(wire):
    result = Response.from_string(wire)
    assert result.code == Response.UNDEFINED_ERROR
    assert result.body == wire


def test_deposit_uses_default_tls_validation_and_timeout():
    api = ApiClient("https://example.org/")
    with patch("requests.post") as post:
        post.return_value.text = "0"
        assert api.deposit("user", 1, amount=5.0).code == Response.SUCCEED
        post.assert_called_once_with(
            "https://example.org/account/deposit",
            json={"login": "user", "session": 1, "amount": 5.0},
            timeout=10,
        )


def test_withdraw_timeout():
    api = ApiClient("https://example.org")
    with patch("requests.post", side_effect=requests.Timeout):
        assert api.withdraw("user", 1, 2.5).code == Response.CONNECTION_ERROR


def test_ping_stops_after_first_success():
    api = ApiClient("https://example.org:8443")
    with patch(
        "socket.create_connection", side_effect=[OSError, MagicMock()]
    ) as connect:
        assert api.ping("example.org", retry_count=2)
    assert connect.call_args_list == [call(("example.org", 8443), timeout=2)] * 2


def test_ping_has_finite_retries():
    with patch("socket.create_connection", side_effect=OSError) as connect:
        assert not ApiClient("https://example.org").ping("example.org", retry_count=2)
    assert connect.call_args_list == [call(("example.org", 443), timeout=2)] * 3
