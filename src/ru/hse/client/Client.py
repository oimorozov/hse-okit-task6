from ru.hse.Account import Account
from ru.hse.IAccountDataSource import IAccountDataSource
from ru.hse.IAuthorizationSource import IAuthorizationSource
from ru.hse.OperationException import OperationException
from ru.hse.OperationResponse import OperationResponse
from ru.hse.client.AccountManager import AccountManager
from ru.hse.client.ApiClient import ApiClient


class Client:
    def __init__(
        self,
        auth_source: IAuthorizationSource | str | None,
        data_source: IAccountDataSource | None,
    ) -> None:
        if isinstance(auth_source, str):
            if data_source is not None:
                raise ValueError("Pass either a server URL or a pair of data sources")
            api = ApiClient(auth_source)
            self.account_manager = AccountManager(api, api)
        else:
            self.account_manager = AccountManager(auth_source, data_source)

    def get_account_manager(self) -> AccountManager:
        return self.account_manager

    def _handle_errors(self, start: int, *specific_codes: int) -> None:
        for error in self.account_manager.get_exceptions()[start:]:
            if error.response.code in (
                OperationResponse.NULL_ARGUMENT,
                OperationResponse.UNDEFINED_ERROR,
                OperationResponse.CONNECTION_ERROR,
                *specific_codes,
            ):
                raise error
            print(error)

    def register(self, login: str | None, password: str | None) -> Account | None:
        size = len(self.account_manager.get_exceptions())
        account = self.account_manager.register(login, password)
        if account is None:
            self._handle_errors(size, OperationResponse.ALREADY_INITIATED)
        return account

    def login(self, login: str | None, password: str | None) -> Account | None:
        size = len(self.account_manager.get_exceptions())
        account = self.account_manager.login(login, password)
        if account is None:
            self._handle_errors(
                size,
                OperationResponse.ALREADY_LOGGED,
                OperationResponse.NO_USER_INCORRECT_PASSWORD,
            )
        return account

    def logout(self, account: Account | None) -> bool:
        size = len(self.account_manager.get_exceptions())
        result = self.account_manager.logout(account)
        if not result:
            self._handle_errors(
                size, OperationResponse.NOT_LOGGED, OperationResponse.INCORRECT_SESSION
            )
        return result

    @staticmethod
    def _balance(response: OperationResponse) -> float:
        if response.code == OperationResponse.SUCCEED:
            if isinstance(response.body, float):
                return response.body
            response = OperationResponse(OperationResponse.INCORRECT_RESPONSE, response)
        if response.code != OperationResponse.INCORRECT_RESPONSE:
            raise OperationException(response)
        print(response)
        return float("nan")

    @staticmethod
    def get_balance(account: Account) -> float:
        return Client._balance(account.get_balance())

    @staticmethod
    def withdraw(account: Account, amount: float) -> float:
        return Client._balance(account.withdraw(amount))

    @staticmethod
    def deposit(account: Account, amount: float) -> float:
        return Client._balance(account.deposit(amount))
