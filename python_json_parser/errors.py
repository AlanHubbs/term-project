"""Errors for invalid JSON, including the line and column where they happened."""


class JsonError(Exception):
    """Keep the message and where the problem was found in the file."""

    def __init__(self, message: str, line: int, column: int):
        self.message = message
        self.line = line
        self.column = column
        super().__init__(f"{message} at line {line}, column {column}")


class LexerError(JsonError):
    """The lexer couldn't read a token, like a number that ends at ``1e+``."""

    pass


class ParserError(JsonError):
    """The parser couldn't put the tokens together into a JSON value.

    A missing colon is one example. The lexer can read both strings.
    The parser checks for the colon between the key and the value.
    """

    pass
