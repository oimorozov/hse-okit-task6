import socket
from urllib.parse import urlsplit

import requests

from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationResponse import OperationResponse


class ApiClient(IAccountDataSource, IAuthorizationSource):
    def __init__(self, url: str) -> None:
        self.connection_uri = url.rstrip("/")

    def _post(self, path: str, **fields: str | int | float) -> OperationResponse:
        try:
            response = requests.post(
                f"{self.connection_uri}/{path}", json=fields, timeout=10
            )
            response.raise_for_status()
        except (requests.ConnectionError, requests.Timeout) as exc:
            return OperationResponse(OperationResponse.CONNECTION_ERROR, str(exc))
        except requests.RequestException as exc:
            return OperationResponse(OperationResponse.UNDEFINED_ERROR, str(exc))
        return OperationResponse.from_string(response.text)

    def withdraw(self, login: str, session: int, balance: float) -> OperationResponse:
        return self._post(
            "account/withdraw", login=login, session=session, amount=balance
        )

    def deposit(self, login: str, session: int, amount: float) -> OperationResponse:
        return self._post(
            "account/deposit", login=login, session=session, amount=amount
        )

    def get_balance(self, login: str, session: int) -> OperationResponse:
        return self._post("account/balance", login=login, session=session)

    def register(self, login: str, password: str) -> OperationResponse:
        return self._post("register", login=login, password=password)

    def login(self, login: str, password: str) -> OperationResponse:
        return self._post("login", login=login, password=password)

    def logout(self, login: str, active_session: int) -> OperationResponse:
        return self._post("account/logout", login=login, session=active_session)

    def ping(self, host: str, retry_count: int) -> bool:
        """Проверить TCP-порт API, повторяя попытку только при ошибках сети."""
        endpoint = urlsplit(self.connection_uri)
        port = endpoint.port or (443 if endpoint.scheme == "https" else 80)
        for _ in range(max(0, retry_count) + 1):
            try:
                with socket.create_connection((host, port), timeout=2):
                    return True
            except OSError:
                continue
        return False
