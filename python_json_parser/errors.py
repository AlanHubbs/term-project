"""Errors for invalid JSON, including the line and column where they happened."""


class JsonError(Exception):
    def __init__(self, message: str, line: int, column: int):
        self.message = message
        self.line = line
        self.column = column
        super().__init__(f"{message} at line {line}, column {column}")


class LexerError(JsonError):
    pass


class ParserError(JsonError):
    pass
