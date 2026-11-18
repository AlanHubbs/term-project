from .tokens import Token, TokenType
from .errors import LexerError

SINGLE_CHAR = {
    "{": TokenType.LBRACE,
    "}": TokenType.RBRACE,
    "[": TokenType.LBRACKET,
    "]": TokenType.RBRACKET,
    ":": TokenType.COLON,
    ",": TokenType.COMMA,
}

KEYWORDS = {
    "true": (TokenType.TRUE, True),
    "false": (TokenType.FALSE, False),
    "null": (TokenType.NULL, None),
}

ESCAPES = {
    '"': '"', "\\": "\\", "/": "/", "b": "\b",
    "f": "\f", "n": "\n", "r": "\r", "t": "\t",
}


class Lexer:
    def __init__(self, text: str):
        self.text = text
        self.pos = 0
        self.line = 1
        self.column = 1

    def peek(self) -> str:
        if self.pos >= len(self.text):
            return ""
        return self.text[self.pos]

    def advance(self) -> str:
        ch = self.peek()
        if ch == "":
            return ""

        self.pos += 1
        if ch == "\n":
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        return ch

    def lex_string(self, line, col) -> Token:
        self.advance()  # Skip the first quote.
        chars = []
        while True:
            ch = self.advance()
            if ch == "":
                raise LexerError("unterminated string", line, col)
            elif ch == '"':
                return Token(TokenType.STRING, "".join(chars), line, col)
            elif ch == "\\":
                escape = self.advance()
                if escape == "":
                    raise LexerError("unterminated escape sequence", line, col)
                if escape in ESCAPES:
                    chars.append(ESCAPES[escape])
                elif escape == "u":
                    hex_digits = ""
                    for _ in range(4):
                        digit = self.advance()
                        if not digit or digit not in "0123456789abcdefABCDEF":
                            raise LexerError(
                                "expected 4 hex digits in Unicode escape", line, col
                            )
                        hex_digits += digit
                    # For now, we read each Unicode escape on its own.
                    chars.append(chr(int(hex_digits, 16)))
                else:
                    raise LexerError(f"invalid escape sequence {escape!r}", line, col)
            elif ord(ch) < 0x20:
                raise LexerError("unescaped control character in string", line, col)
            else:
                chars.append(ch)

    def lex_number(self, line, col) -> Token:
        start = self.pos
        if self.peek() == "-":
            self.advance()

        if self.peek() == "0":
            self.advance()
            if self.peek().isdigit():
                raise LexerError("leading zeros not allowed", line, col)
        # Check for end of input first because "" counts as part of any string.
        elif self.peek() and self.peek() in "123456789":
            while self.peek() and self.peek() in "0123456789":
                self.advance()
        else:
            raise LexerError("expected digit", line, col)

        if self.peek() == ".":
            self.advance()
            if not self.peek() or self.peek() not in "0123456789":
                raise LexerError("expected digit after decimal point", line, col)
            while self.peek() and self.peek() in "0123456789":
                self.advance()

        if self.peek() and self.peek() in "eE":
            self.advance()
            if self.peek() and self.peek() in "+-":
                self.advance()
            if not self.peek() or self.peek() not in "0123456789":
                raise LexerError("expected digit in exponent", line, col)
            while self.peek() and self.peek() in "0123456789":
                self.advance()

        text = self.text[start:self.pos]
        value = float(text) if any(ch in text for ch in ".eE") else int(text)
        return Token(TokenType.NUMBER, value, line, col)

    def tokenize(self) -> list[Token]:
        tokens = []
        while self.pos < len(self.text):
            ch = self.peek()
            # Save where this token starts.
            line, col = self.line, self.column
            if ch in " \t\r\n":
                self.advance()
            elif ch in SINGLE_CHAR:
                self.advance()
                tokens.append(Token(SINGLE_CHAR[ch], None, line, col))
            elif ch == '"':
                tokens.append(self.lex_string(line, col))
            elif ch == "-" or ch.isdigit():
                tokens.append(self.lex_number(line, col))
            elif ch.isalpha():
                start = self.pos
                while self.peek().isalpha():
                    self.advance()
                word = self.text[start:self.pos]

                if word not in KEYWORDS:
                    raise LexerError(f"unexpected literal '{word}'", line, col)

                token_type, value = KEYWORDS[word]
                tokens.append(Token(token_type, value, line, col))
            else:
                raise LexerError(f"unexpected character {ch!r}", line, col)
        tokens.append(Token(TokenType.EOF, None, self.line, self.column))
        return tokens
