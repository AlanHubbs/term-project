"""Break the JSON text into pieces the parser can read."""

from .tokens import Token, TokenType, JsonNumber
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
    """Keep track of where I am in the text as I read each token."""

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
        """Read to the closing quote and turn any escapes into characters.

        Some characters, like the shield in the demo, use two Unicode
        escapes together. The lexer reads them as one character.
        """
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
                    chars.append(self.read_unicode_escape(line, col))
                else:
                    raise LexerError(f"invalid escape sequence {escape!r}", line, col)
            elif ord(ch) < 0x20:
                raise LexerError("unescaped control character in string", line, col)
            else:
                chars.append(ch)

    def read_four_hex_digits(self, line, col) -> int:
        digits = ""
        for _ in range(4):
            digit = self.advance()
            if not digit or digit not in "0123456789abcdefABCDEF":
                raise LexerError("expected 4 hex digits in Unicode escape", line, col)
            digits += digit
        return int(digits, 16)

    def read_unicode_escape(self, line, col) -> str:
        code = self.read_four_hex_digits(line, col)

        if 0xD800 <= code <= 0xDBFF:
            # The first half needs a second Unicode escape right after it.
            if not self.text.startswith("\\u", self.pos):
                raise LexerError("expected the second half of a Unicode pair", line, col)
            self.advance()  # Skip the backslash.
            self.advance()  # Skip the u.
            low = self.read_four_hex_digits(line, col)
            if not 0xDC00 <= low <= 0xDFFF:
                raise LexerError("expected the second half of a Unicode pair", line, col)
            code = 0x10000 + (code - 0xD800) * 1024 + (low - 0xDC00)
        elif 0xDC00 <= code <= 0xDFFF:
            raise LexerError("missing the first half of a Unicode pair", line, col)

        return chr(code)

    def lex_number(self, line, col) -> Token:
        """Check the number and keep the exact text from the file.

        I save where the number starts and take a slice when I reach the
        end. That keeps both zeros in ``1.00`` and lets me print ``1e400``
        as it was written.
        """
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
        return Token(TokenType.NUMBER, JsonNumber(text), line, col)

    def tokenize(self) -> list[Token]:
        """Read the whole text and return the tokens in order.

        Each token gets its starting line and column. I add an end marker
        after the last token so the parser knows where the file ends.
        """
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
