"""Validate or pretty-print a JSON file from the command line."""
import argparse
from pathlib import Path
import sys

from .errors import JsonError
from .parser import parse
from .pretty import pretty
from .tokens import JsonObject


def get_field(value, name):
    if isinstance(value, JsonObject):
        for key, item in value.pairs:
            if key == name:
                return item
    return None


def print_mask(value):
    transmission = get_field(value, 'interceptedTransmission')
    rows = get_field(transmission, 'mask')
    if not isinstance(rows, list) or not rows:
        return False
    if not all(
        isinstance(row, str) and row.isascii() and (not row or row.isprintable())
        for row in rows
    ):
        return False
    print('\n'.join(rows))
    return True


def main() -> None:
    arguments = argparse.ArgumentParser(description=__doc__)
    arguments.add_argument('file', metavar='FILE', type=Path)
    mode = arguments.add_mutually_exclusive_group()
    mode.add_argument('--pretty', action='store_true', help='print formatted JSON')
    mode.add_argument('--mask', action='store_true', help='print the Doctor Doom mask from the demo')
    arguments.add_argument('--indent', type=int, default=2, help='indent width (default: 2)')
    args = arguments.parse_args()

    try:
        value = parse(args.file.read_text(encoding='utf-8'))
        if args.mask:
            if not print_mask(value):
                print(f'{args.file}: expected text rows for the Doom mask', file=sys.stderr)
                raise SystemExit(1)
            return
        output = pretty(value, indent=args.indent) if args.pretty else 'valid'
    except JsonError as error:
        print(f'{args.file}:{error.line}:{error.column}: {error.message}', file=sys.stderr)
        raise SystemExit(1) from None
    except (OSError, UnicodeError) as error:
        print(f'{args.file}: {error}', file=sys.stderr)
        raise SystemExit(1) from None
    print(output)


if __name__ == '__main__':
    main()
