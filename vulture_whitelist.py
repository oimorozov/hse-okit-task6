"""Вызовы из тестов не видны при отдельной проверке src."""

from ru.hse.client.ApiClient import ApiClient
from ru.hse.client.Client import Client

ApiClient.ping
Client.get_account_manager
