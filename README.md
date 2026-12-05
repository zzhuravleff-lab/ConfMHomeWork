# Транслятор учебного конфигурационного языка в TOML (Вариант №10)

## 1. Общее описание
Инструмент командной строки на Python для разбора конфигураций учебного языка
(вариант №10) с использованием специализированного парсера **Lark**,
вычислением констант на этапе трансляции и выводом результата в формате TOML
в стандартный поток вывода (`stdout`). Входной текст читается из файла, путь к
которому задаётся ключом командной строки.

Поддерживаемые конструкции языка (вариант №10):
- Многострочные комментарии `{{!-- ... --}}` и однострочные комментарии `// ...`
  (а также `-- ...`).
- Числа формата `\d+\.\d*` (например, `1.5`, `10.`).
- Строки формата `q(...)` (с поддержкой экранирования `\)` и `\\`).
- Массивы формата `[ значение; значение; ... ]` с произвольной вложенностью.
- Имена идентификаторов формата `[a-z]+`.
- Объявление констант на этапе трансляции: `def имя := значение`.
- Вычисление констант на этапе трансляции: `${имя}`.

## 2. Описание всех функций и настроек
- **Параметры командной строки (`src/cli.py`)**:
  - `-i`, `--input <путь>` — обязательный ключ командной строки, указывающий путь
    к входному файлу конфигурации. Результирующий TOML печатается в `stdout`,
    сообщения об ошибках — в `stderr`.
- **Синтаксический разбор (`src/parser.py`, `src/ast_nodes.py`)**:
  - `create_parser()` — создаёт парсер LALR на базе грамматики `GRAMMAR` с
    помощью библиотеки `lark`.
  - `parse_configuration(source, parser=None)` — разбирает исходный текст и
    строит список узлов AST (`ConstDecl`, `ConstRef`, `NumberLiteral`,
    `StringLiteral`, `ArrayLiteral`, `EntryItem`), при синтаксических ошибках
    выбрасывает `ParseConfigError`.
- **Вычисление констант и сериализация (`src/evaluator.py`, `src/toml_serializer.py`, `src/translator.py`)**:
  - `evaluate_entries(entries)` — регистрирует константы, проверяет их на
    повторное объявление, неизвестные ссылки и циклы, вычисляет значения
    ключей конфигурации.
  - `serialize_to_toml(config)` — преобразует вычисленные значения в валидный
    текст формата TOML.
  - `translate_to_toml(source)` — объединяет разбор, вычисление констант и
    генерацию TOML.

## 3. Описание команд для сборки проекта и запуска тестов
Перед запуском активируйте виртуальное окружение проекта (например, `.venv`) и
установите зависимости:
```powershell
pip install -r requirements.txt
```

Запуск транслятора на примере конфигурации (Windows, PowerShell / CMD):
```powershell
.\run.bat run
```
или напрямую через модуль Python:
```powershell
python -m src.cli -i examples/web_service.cfg
```

Запуск всех модульных тестов:
```powershell
.\run.bat test
```
или напрямую:
```powershell
python -m unittest discover -s tests -v
```

Очистка кэша и временных папок:
```powershell
.\run.bat clean
```

*(На Linux/macOS вместо `.\run.bat ...` можно использовать `python3 -m src.cli ...` и `python3 -m unittest discover -s tests -v`.)*

## 4. Примеры использования

### Как запустить свой конфигурационный файл
1. Создайте файл, например `my_config.cfg`, с описанием констант и ключей.
2. Передайте путь к нему через ключ `-i` (или `--input`):
```powershell
python -m src.cli -i my_config.cfg
```
Чтобы сохранить результат TOML в файл, можно перенаправить `stdout`:
```powershell
python -m src.cli -i my_config.cfg > output.toml
```

### Пример 1. Конфигурация веб-сервиса (`examples/web_service.cfg`)
Входной файл (`examples/web_service.cfg`):
```text
{{!-- Конфигурация параметров веб-сервиса и пулов подключений --}}
-- Базовые таймауты и пороги
def timeout := 2.5
def retries := 3.0
def worker := q(api-worker)

service = q(checkout-service)
connecttimeout = ${timeout}
retrycount = ${retries}
endpoints = [
    q(https://auth.internal);
    q(https://billing.internal);
    [q(fallback-1); q(fallback-2); ${worker}];
]
```
Команда запуска:
```powershell
python -m src.cli -i examples/web_service.cfg
```
Ожидаемый вывод в `stdout`:
```toml
service = "checkout-service"
connecttimeout = 2.5
retrycount = 3.0
endpoints = ["https://auth.internal", "https://billing.internal", ["fallback-1", "fallback-2", "api-worker"]]
```

### Пример 2. Конфигурация автономного робота (`examples/robotics.cfg`)
Входной файл (`examples/robotics.cfg`):
```text
{{!-- Конфигурация навигации и телеметрии мобильного робота --}}
// Частота опроса лидара и скорость движения
def lidarhz := 40.0
def maxspeed := 1.25
def frameid := q(base_link)

robotname = q(rover-alpha)
scanrate = ${lidarhz}
speedlimit = ${maxspeed}
waypoints = [
    [0.0; 0.0; ${frameid}];
    [1.5; 2.0; ${frameid}];
    [4.25; 2.0; q(goal_zone)];
]
```
Команда запуска:
```powershell
python -m src.cli -i examples/robotics.cfg
```
Ожидаемый вывод в `stdout`:
```toml
robotname = "rover-alpha"
scanrate = 40.0
speedlimit = 1.25
waypoints = [[0.0, 0.0, "base_link"], [1.5, 2.0, "base_link"], [4.25, 2.0, "goal_zone"]]
```