"""The tokens the lexer makes and the values the parser puts together."""

from dataclasses import dataclass
from enum import Enum, auto


class TokenType(Enum):
    """The kinds of tokens the lexer can find, including the end marker."""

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
    """Hold the number text so it prints the same way it was written."""

    text: str


@dataclass
class JsonObject:
    """Hold the key and value pairs in order, including repeated keys."""

    pairs: list[tuple[str, object]]


@dataclass
class Token:
    """Hold the token kind, its value if it has one, and where it started."""

    type: TokenType
    value: str | JsonNumber | bool | None
    line: int
    column: int
