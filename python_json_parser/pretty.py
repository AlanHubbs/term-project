"""Format parsed JSON values without using the standard JSON library."""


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
    padding = ' ' * (indent * level)
    child_padding = ' ' * (indent * (level + 1))
    if isinstance(value, dict):
        if not value:
            return '{}'
        members = [
            child_padding + quote_string(key) + ': ' + pretty(item, indent, level + 1)
            for key, item in value.items()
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
    if isinstance(value, (int, float)):
        return str(value)
    if value is None:
        return 'null'
    raise TypeError(f'unsupported value type: {type(value).__name__}')
