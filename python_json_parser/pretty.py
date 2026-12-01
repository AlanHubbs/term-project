"""Write the parsed value back out as readable JSON."""
from .tokens import JsonNumber, JsonObject


ESCAPES = {
    '"': '\\"', '\\': '\\\\', '\b': '\\b', '\f': '\\f',
    '\n': '\\n', '\r': '\\r', '\t': '\\t',
}


def quote_string(value: str) -> str:
    chars = []
    for ch in value:
        code = ord(ch)
        if ch in ESCAPES:
            chars.append(ESCAPES[ch])
        elif code < 0x20 or code > 0x7E:
            if code > 0xFFFF:
                # Use two Unicode escapes to fit this character in ASCII.
                code -= 0x10000
                chars.append(f'\\u{0xD800 + (code >> 10):04x}')
                chars.append(f'\\u{0xDC00 + (code & 0x3FF):04x}')
            else:
                chars.append(f'\\u{code:04x}')
        else:
            chars.append(ch)
    return '"' + ''.join(chars) + '"'


def pretty(value, indent=2, level=0) -> str:
    """Format the value with spaces and line breaks.

    When I get to an array or object, I format the values inside it one
    level deeper. Numbers use the text I saved, and object pairs print
    in the order they were read.
    """
    padding = ' ' * (indent * level)
    child_padding = ' ' * (indent * (level + 1))
    if isinstance(value, (JsonObject, dict)):
        pairs = value.pairs if isinstance(value, JsonObject) else value.items()
        if not pairs:
            return '{}'
        members = [
            child_padding + quote_string(key) + ': ' + pretty(item, indent, level + 1)
            for key, item in pairs
        ]
        return '{\n' + ',\n'.join(members) + '\n' + padding + '}'
    if isinstance(value, list):
        if not value:
            return '[]'
        items = [child_padding + pretty(item, indent, level + 1) for item in value]
        return '[\n' + ',\n'.join(items) + '\n' + padding + ']'
    if isinstance(value, str):
        return quote_string(value)
    # Check for booleans first because Python also treats them as integers.
    if isinstance(value, bool):
        return 'true' if value else 'false'
    if isinstance(value, JsonNumber):
        return value.text
    if isinstance(value, (int, float)):
        return str(value)
    if value is None:
        return 'null'
    raise TypeError(f'unsupported value type: {type(value).__name__}')
