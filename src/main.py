#!/usr/bin/env python3
"""Routes support requests from JSON and CSV files."""

import argparse
import csv
import json
import sys
from pathlib import Path


CATEGORY_RULES = (
    ("access", ("войти", "пароль", "нет доступа")),
    ("billing", ("оплата", "счет", "тариф", "спис")),
    ("bug", ("ошибка", "не работает", "падает", "недоступен")),
)
HIGH_PRIORITY_MARKERS = ("срочно", "критично", "недоступен всем")


def _normalize_record(record, position):
    """Normalizes and validates one input record."""
    if not isinstance(record, dict):
        raise ValueError(f"запись {position} должна быть объектом")

    normalized = {}
    for field in ("id", "text"):
        value = record.get(field)
        if value is None:
            raise ValueError(
                f"в записи {position} отсутствует или пусто поле '{field}'"
            )
        value = str(value).strip()
        if not value:
            raise ValueError(
                f"в записи {position} отсутствует или пусто поле '{field}'"
            )
        normalized[field] = value
    return normalized


def _normalize_records(records):
    """Normalizes and validates a list of input records."""
    if not isinstance(records, list):
        raise ValueError("входной JSON должен содержать массив обращений")
    return [
        _normalize_record(record, position)
        for position, record in enumerate(records, start=1)
    ]


def read_json(path):
    """Reads and validates requests from a JSON array."""
    with Path(path).open(encoding="utf-8") as file:
        return _normalize_records(json.load(file))


def read_csv(path):
    """Reads and validates requests from a CSV file with a header row."""
    with Path(path).open(encoding="utf-8", newline="") as file:
        return _normalize_records(list(csv.DictReader(file)))


def load_requests(path):
    """Selects a reader based on the input file extension."""
    suffix = Path(path).suffix.lower()
    if suffix == ".json":
        return read_json(path)
    if suffix == ".csv":
        return read_csv(path)
    raise ValueError("поддерживаются только файлы JSON и CSV")


def normalize_text(text):
    """Prepares text for case-insensitive rule matching."""
    return text.lower().replace("ё", "е")


def get_category(text):
    """Returns the first matching category or 'other'."""
    for category, markers in CATEGORY_RULES:
        if any(marker in text for marker in markers):
            return category
    return "other"


def get_priority(text, category):
    """Returns the priority defined by the routing rules."""
    if any(marker in text for marker in HIGH_PRIORITY_MARKERS):
        return "high"
    if category in ("access", "bug"):
        return "medium"
    return "low"


def route_request(request):
    """Routes one normalized request."""
    text = normalize_text(request["text"])
    category = get_category(text)
    return {
        "id": request["id"],
        "category": category,
        "priority": get_priority(text, category),
    }


def save_results(path, results):
    """Writes routing results as a JSON array."""
    with Path(path).open("w", encoding="utf-8") as file:
        json.dump(results, file, ensure_ascii=False, indent=2)
        file.write("\n")


def main():
    """Runs the command-line interface."""
    parser = argparse.ArgumentParser(
        description="Определяет категорию и приоритет обращений поддержки."
    )
    parser.add_argument(
        "--input", required=True, help="путь к входному файлу JSON или CSV"
    )
    parser.add_argument(
        "--output", required=True, help="путь для сохранения итогового JSON"
    )
    args = parser.parse_args()

    try:
        requests = load_requests(args.input)
        results = [route_request(request) for request in requests]
        save_results(args.output, results)
    except FileNotFoundError:
        print("Ошибка: входной файл не найден", file=sys.stderr)
    except json.JSONDecodeError:
        print("Ошибка: поврежден JSON-файл", file=sys.stderr)
    except (ValueError, csv.Error) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
    except OSError as error:
        print(f"Ошибка работы с файлом: {error}", file=sys.stderr)
    else:
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
