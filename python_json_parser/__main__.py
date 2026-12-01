"""Validate or pretty-print a JSON file from the command line."""
import argparse
from pathlib import Path
import sys

from .errors import JsonError
from .parser import parse
from .pretty import pretty


def main() -> None:
    """Read the file and print either valid or the formatted JSON."""
    arguments = argparse.ArgumentParser(description=__doc__)
    arguments.add_argument('file', metavar='FILE', type=Path)
    arguments.add_argument('--pretty', action='store_true', help='print formatted JSON')
    arguments.add_argument('--indent', type=int, default=2, help='indent width (default: 2)')
    args = arguments.parse_args()

    try:
        value = parse(args.file.read_text(encoding='utf-8'))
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
