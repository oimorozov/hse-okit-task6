import os
import shutil
import socket
import time
from pathlib import Path
from secrets import token_hex
from subprocess import PIPE, Popen, TimeoutExpired  # nosec B404

import pytest
import requests

from ru.hse.client.Client import Client


def _wait_server(process: Popen, url: str) -> None:
    deadline = time.monotonic() + 20
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"Java exited with code {process.returncode}")
        try:
            reply = requests.get(url, timeout=1)
            if reply.ok and "Server is online" in reply.text:
                return
        except (requests.ConnectionError, requests.Timeout):
            time.sleep(0.1)
            continue
        time.sleep(0.1)
    raise RuntimeError(f"Server did not start at {url}")


@pytest.fixture(scope="module")
def server_for_tests(tmp_path_factory):
    external = os.getenv("SERVER_URL")
    if external:
        yield external
        return

    java = shutil.which("java")
    if java is None:
        raise RuntimeError("Java 17 or later is required")
    jar = Path(__file__).resolve().parents[4] / "server" / "HomeTask04Java.jar"
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    url = f"http://127.0.0.1:{port}"

    # Только локальный JAR, абсолютные пути и числовой порт. Оболочки нет.
    with Popen(  # nosec B603
        [str(Path(java).resolve()), "-jar", str(jar), str(port)],
        cwd=tmp_path_factory.mktemp("accounts"),
        stdin=PIPE,
        text=True,
    ) as process:
        try:
            _wait_server(process, url)
            yield url
        finally:
            try:
                process.communicate("stop\n", timeout=5)
            except TimeoutExpired:
                process.kill()
                process.wait()


class TestServerClientSystem:
    def test_client_register_success(self, server_for_tests):
        client = Client(server_for_tests, None)
        login = f"loginRegisterCorrect_{token_hex(8)}"
        account = client.register(login, token_hex(12))
        assert account is not None
        # При первом запуске сервер нумерует сессии с нуля.
        assert account.active_session is not None
        assert client.logout(account)

    def test_client_login_success(self, server_for_tests):
        client = Client(server_for_tests, None)
        login = f"loginCorrectForRelogin_{token_hex(8)}"
        password = token_hex(12)
        account = client.register(login, password)
        assert client.logout(account)

        account = client.login(login, password)
        assert account is not None
        assert account.active_session is not None
        assert client.logout(account)

    def test_balance_after_deposit_and_withdrawal(self, server_for_tests):
        client = Client(server_for_tests, None)
        account = client.register(f"balance_{token_hex(8)}", token_hex(12))
        assert account is not None
        initial = client.get_balance(account)
        assert client.deposit(account, 12.5) == initial + 12.5
        assert client.withdraw(account, 4.25) == initial + 8.25
        assert client.get_balance(account) == initial + 8.25
        assert client.logout(account)
