# Ручная проверка маршрутизатора обращений

| Сценарий | Команда | Ожидаемый результат | Фактический результат | Код завершения | Статус |
|---|---|---|---|---|---|
| Корректный JSON | `python3 src/main.py --input datasets/requests.json --output src/result.json` | Результат совпадает с `datasets/expected-results.json` по `id` | Совпадение для всех 6 записей по `id` | 0 | PASS |
| Корректный CSV | `python3 src/main.py --input datasets/requests.csv --output src/result.json` | Результат совпадает с `datasets/expected-results.json` по `id` | Совпадение для всех 4 записей по `id` | 0 | PASS |
| Отсутствующий файл | `python3 src/main.py --input datasets/does-not-exist.json --output src/result.json` | Понятное сообщение об ошибке и ненулевой код | `Ошибка: входной файл не найден`; traceback отсутствует | 1 | PASS |
| Поврежденный JSON | `printf '[{"id":"bad-002","text":"Тест"}' > /tmp/broken.json && python3 src/main.py --input /tmp/broken.json --output /tmp/out.json` | Понятное сообщение об ошибке и ненулевой код | `Ошибка: поврежден JSON-файл`; traceback отсутствует | 1 | PASS |
| Запись без `text` | `python3 src/main.py --input datasets/missing-field.json --output src/result.json` | Понятное сообщение об ошибке и ненулевой код | `Ошибка: в записи 1 отсутствует или пусто поле 'text'`; traceback отсутствует | 1 | PASS |

Поврежденный JSON создается во временной папке и не добавляется в репозиторий.
После проверки CSV команда обработки JSON была выполнена повторно. Поэтому
итоговый `src/result.json` создан текущей версией программы из
`datasets/requests.json`.
