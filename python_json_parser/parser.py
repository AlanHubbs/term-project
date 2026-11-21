from .tokens import JsonObject, Token, TokenType
from .errors import ParserError
from .lexer import Lexer


TOKEN_TEXT = {
    TokenType.LBRACE: "{",
    TokenType.RBRACE: "}",
    TokenType.LBRACKET: "[",
    TokenType.RBRACKET: "]",
    TokenType.COLON: ":",
    TokenType.COMMA: ",",
    TokenType.TRUE: "true",
    TokenType.FALSE: "false",
    TokenType.NULL: "null",
}


def describe_token(token: Token) -> str:
    if token.type == TokenType.EOF:
        return "end of input"
    if token.type in TOKEN_TEXT:
        return repr(TOKEN_TEXT[token.type])
    if token.type == TokenType.STRING:
        escaped = token.value.encode("unicode_escape").decode("ascii").replace('"', '\\"')
        return f'string "{escaped}"'
    if token.type == TokenType.NUMBER:
        return token.value.text
    return repr(token.value)


class Parser:
    def __init__(self, tokens: list[Token]):
        self.tokens = tokens
        self.pos = 0

    def peek(self) -> Token:
        return self.tokens[self.pos]

    def advance(self) -> Token:
        token = self.peek()
        # Stay on EOF so peek() can still read it.
        if token.type != TokenType.EOF:
            self.pos += 1
        return token

    def expect(self, ttype: TokenType, what: str) -> Token:
        token = self.peek()
        if token.type != ttype:
            raise ParserError(
                f"expected {what}, found {describe_token(token)}",
                token.line, token.column,
            )
        return self.advance()

    def parse_json(self):
        value = self.parse_value()
        # A JSON file can only have one value at the top level.
        self.expect(TokenType.EOF, "end of input")
        return value

    def parse_value(self):
        tok = self.peek()
        match tok.type:
            case TokenType.LBRACE:
                return self.parse_object()
            case TokenType.LBRACKET:
                return self.parse_array()
            case (TokenType.STRING | TokenType.NUMBER | TokenType.TRUE
                  | TokenType.FALSE | TokenType.NULL):
                return self.advance().value
            case _:
                raise ParserError(
                    f"expected a value, found {describe_token(tok)}",
                    tok.line, tok.column,
                )

    def parse_object(self):
        self.expect(TokenType.LBRACE, "'{'")
        pairs = []
        if self.peek().type == TokenType.RBRACE:
            self.advance()
            return JsonObject(pairs)

        while True:
            # Keep each entry, even if its key has already appeared.
            pairs.append(self.parse_member())
            if self.peek().type == TokenType.COMMA:
                self.advance()
            else:
                self.expect(TokenType.RBRACE, "',' or '}'")
                return JsonObject(pairs)

    def parse_member(self):
        key = self.expect(TokenType.STRING, "a string key").value
        self.expect(TokenType.COLON, "':'")
        return key, self.parse_value()

    def parse_array(self):
        self.expect(TokenType.LBRACKET, "'['")
        result = []
        if self.peek().type == TokenType.RBRACKET:
            self.advance()
            return result
        while True:
            result.append(self.parse_value())
            if self.peek().type == TokenType.COMMA:
                self.advance()
            else:
                self.expect(TokenType.RBRACKET, "',' or ']'")
                return result


def parse(text: str):
    try:
        return Parser(Lexer(text).tokenize()).parse_json()
    except RecursionError:
        raise ParserError("nesting too deep", 1, 1) from None
