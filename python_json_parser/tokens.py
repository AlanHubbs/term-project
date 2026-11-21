from dataclasses import dataclass
from enum import Enum, auto


class TokenType(Enum):
    LBRACE = auto()
    RBRACE = auto()
    LBRACKET = auto()
    RBRACKET = auto()
    COLON = auto()
    COMMA = auto()
    STRING = auto()
    NUMBER = auto()
    TRUE = auto()
    FALSE = auto()
    NULL = auto()
    EOF = auto()

@dataclass
class JsonNumber:
    text: str


@dataclass
class JsonObject:
    pairs: list[tuple[str, object]]


@dataclass
class Token:
    type: TokenType
    value: str | JsonNumber | bool | None
    line: int
    column: int
