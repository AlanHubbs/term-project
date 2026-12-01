SML source
==========

types.sml
---------

This is where I set up what a token holds and what kinds of values the
parser can build. When the lexer reads ``42``, it makes
``NumberToken "42"`` so the number keeps its original text.

.. literalinclude:: ../sml_json_parser/types.sml
   :language: sml
   :linenos:

lexer.sml
---------

I turn the text into a list first. Each call gets the characters it still
has left to read. The lexer saves where each token starts and adds an end
marker after the last one.

.. literalinclude:: ../sml_json_parser/lexer.sml
   :language: sml
   :linenos:

parser.sml
----------

When I read a value, I get back that value and the tokens that are left.
For ``true false``, I get back ``true`` with ``false`` still in the
list. The last check expects the end of the file, so it catches that extra
token.

.. literalinclude:: ../sml_json_parser/parser.sml
   :language: sml
   :linenos:

pretty.sml
----------

This is the part that puts spaces and line breaks around the values. The
spaces inside a string stay as they were, so the rows of the Doom mask
still line up.

.. literalinclude:: ../sml_json_parser/pretty.sml
   :language: sml
   :linenos:

main.sml
--------

This is where I read the file and pass the text to the parser. If it
works, I can print ``valid`` or use ``--pretty`` to show the JSON. If
there's a parser error, this is where the message and location get printed.

.. literalinclude:: ../sml_json_parser/main.sml
   :language: sml
   :linenos:
