Python API
==========

Parsing
-------

.. automodule:: python_json_parser.parser

.. autofunction:: python_json_parser.parser.parse

.. autoclass:: python_json_parser.parser.Parser
   :members: parse_json, parse_value, parse_object, parse_array

Lexing
------

.. automodule:: python_json_parser.lexer

.. autoclass:: python_json_parser.lexer.Lexer
   :members: tokenize, lex_number, lex_string

Values and tokens
-----------------

.. automodule:: python_json_parser.tokens

.. autoclass:: python_json_parser.tokens.JsonNumber

.. autoclass:: python_json_parser.tokens.JsonObject

.. autoclass:: python_json_parser.tokens.Token

.. autoclass:: python_json_parser.tokens.TokenType

Formatting
----------

.. automodule:: python_json_parser.pretty

.. autofunction:: python_json_parser.pretty.pretty

Errors
------

.. automodule:: python_json_parser.errors

.. autoexception:: python_json_parser.errors.JsonError

.. autoexception:: python_json_parser.errors.LexerError

.. autoexception:: python_json_parser.errors.ParserError

Running from the terminal
-------------------------

.. autofunction:: python_json_parser.__main__.main
