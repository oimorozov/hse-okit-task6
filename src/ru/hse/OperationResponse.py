from __future__ import annotations

import base64
import struct
from typing import ClassVar

from javaobj.constants import ClassDescFlags, StreamConstants, TerminalCode, TypeCode


def _java_name(name: bytes) -> bytes:
    """Имена классов и полей в ASCII с двухбайтовым префиксом длины."""
    return struct.pack(">H", len(name)) + name


def _java_header(name: bytes, serial_uid: int, field: TypeCode) -> bytes:
    """ObjectOutputStream для Long или Double без последних 8 байт поля value.

    serialVersionUID и структура заголовков соответствуют результату
    new OperationResponse(0, 0L).toResultString() и варианту с 0.0 из JAR.
    """
    stream = struct.pack(
        ">HHBB",
        StreamConstants.STREAM_MAGIC,
        StreamConstants.STREAM_VERSION,
        TerminalCode.TC_OBJECT,
        TerminalCode.TC_CLASSDESC,
    )
    flags = ClassDescFlags.SC_SERIALIZABLE
    wrapper = (
        _java_name(name)
        + struct.pack(">qBHB", serial_uid, flags, 1, field)
        + _java_name(b"value")
        + bytes([TerminalCode.TC_ENDBLOCKDATA])
    )
    # Общий суперкласс java.lang.Number не содержит полей.
    number = (
        bytes([TerminalCode.TC_CLASSDESC])
        + _java_name(b"java.lang.Number")
        + struct.pack(">qBH", -8742448824652078965, flags, 0)
        + bytes([TerminalCode.TC_ENDBLOCKDATA, TerminalCode.TC_NULL])
    )
    return stream + wrapper + number


_LONG_HEADER = _java_header(b"java.lang.Long", 4290774380558885855, TypeCode.TYPE_LONG)
_DOUBLE_HEADER = _java_header(
    b"java.lang.Double", -9172774392245257468, TypeCode.TYPE_DOUBLE
)


class OperationResponse:
    # Константы кодов
    SUCCEED = 0
    ALREADY_LOGGED = 1
    NOT_LOGGED = 2
    NO_USER_INCORRECT_PASSWORD = 3
    INCORRECT_RESPONSE = 4
    UNDEFINED_ERROR = 5
    INCORRECT_SESSION = 6
    NO_MONEY = 7
    ENCODING_ERROR = 8
    ALREADY_INITIATED = 9
    NULL_ARGUMENT = 10
    CONNECTION_ERROR = 11

    NOT_LOGGED_RESPONSE: ClassVar[OperationResponse]
    INCORRECT_SESSION_RESPONSE: ClassVar[OperationResponse]
    CONNECTION_ERROR_RESPONSE: ClassVar[OperationResponse]

    def __init__(self, code: int, body: object = None):
        self.code = code
        self.body = body

    def to_result_string(self) -> str:
        if self.body is None:
            return str(self.code)
        if isinstance(self.body, str):
            return f"{self.code}|1|{self.body}"
        if isinstance(self.body, OperationResponse):
            return f"{self.code}|3|{self.body.to_result_string()}"
        return f"{self.code}|2|{self._response_to_string(self.body)}"

    @classmethod
    def from_string(cls, string: str) -> OperationResponse:
        try:
            parts = string.split("|", 2)
            code = int(parts[0])
            if code < 0:
                raise ValueError("Negative response code")
            if len(parts) == 1:
                return cls(code)
            _, mode, body = parts
            if mode == "1":
                return cls(code, body)
            if mode == "2":
                return cls(code, cls._response_from_string(body))
            if mode == "3":
                return cls(code, cls.from_string(body))
            raise ValueError("Unknown response mode")
        except (ValueError, RecursionError):
            return cls(cls.UNDEFINED_ERROR, string)

    @classmethod
    def code_to_error_message(cls, code: int) -> str:
        messages = {
            cls.SUCCEED: "SUCCEED",
            cls.ALREADY_LOGGED: "ALREADY LOGGED OR REGISTERED",
            cls.NOT_LOGGED: "NOT LOGGED",
            cls.NO_USER_INCORRECT_PASSWORD: "INCORRECT PASSWORD OR NO SUCH USER",
            cls.INCORRECT_RESPONSE: "INCORRECT RESPONCE",
            cls.UNDEFINED_ERROR: "UNDEFINED ERROR",
            cls.INCORRECT_SESSION: "INCORRECT SESSION NUMBER",
            cls.NO_MONEY: "NOT ENOUGH MONEYS ON BALANCE",
            cls.ENCODING_ERROR: "ENCODING CANNOT BE MADE",
            cls.ALREADY_INITIATED: "ACCOUNT WAS ALREADY INITIATED",
            cls.NULL_ARGUMENT: "Null argument is prohibited",
            cls.CONNECTION_ERROR: "No connection to server",
        }
        return messages.get(code, f"CODE_{code}")

    def __str__(self) -> str:
        message = self.code_to_error_message(self.code)
        return message if self.body is None else f"{message}[{self.body}]"

    @staticmethod
    def _response_to_string(obj: object) -> str:
        if isinstance(obj, int) and not isinstance(obj, bool):
            data = _LONG_HEADER + obj.to_bytes(8, "big", signed=True)
        elif isinstance(obj, float):
            data = _DOUBLE_HEADER + struct.pack(">d", obj)
        else:
            raise TypeError("Expected a session number or balance")
        return base64.b64encode(data).decode("ascii")

    @staticmethod
    def _response_from_string(string: str) -> int | float:
        data = base64.b64decode(string, validate=True)
        header, value = data[:-8], data[-8:]
        if header == _LONG_HEADER:
            return int.from_bytes(value, "big", signed=True)
        if header == _DOUBLE_HEADER:
            return struct.unpack(">d", value)[0]
        raise ValueError("Expected java.lang.Long or java.lang.Double")


OperationResponse.NOT_LOGGED_RESPONSE = OperationResponse(OperationResponse.NOT_LOGGED)
OperationResponse.INCORRECT_SESSION_RESPONSE = OperationResponse(
    OperationResponse.INCORRECT_SESSION
)
OperationResponse.CONNECTION_ERROR_RESPONSE = OperationResponse(
    OperationResponse.CONNECTION_ERROR
)
