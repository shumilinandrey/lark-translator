import argparse
import sys
from pathlib import Path

import yaml

from src.translator import ConfigError, translate


def parse_args(argv=None):
    """Прочитать пути входного и выходного файлов"""
    parser = argparse.ArgumentParser(description='Конфигурация -> YAML')
    parser.add_argument('-i', '--input', required=True, type=Path)
    parser.add_argument('-o', '--output', required=True, type=Path)
    return parser.parse_args(argv)


def main(argv=None):
    """Преобразовать файл, вернуть код завершения"""
    args = parse_args(argv)
    try:
        text = args.input.read_text(encoding='utf-8')
        data = translate(text)
        output = yaml.safe_dump(data, sort_keys=False, allow_unicode=True)
        args.output.write_text(output, encoding='utf-8')
    except (ConfigError, OSError, UnicodeError, RecursionError) as error:
        print(f'Ошибка: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
