## Игра «Крестики‑нолики» (TCP клиент/сервер)

Демо пример клиент‑серверного приложения на Python (sockets) для игры «Крестики‑нолики» между двумя клиентами.

### Возможности
- **Сервер**: принимает до 2 клиентов, проверяет корректность хода, определяет победителя.
- **Клиент**: подключается и отправляет ходы формата `row col` (нумерация с 0).

### Требования
- **Python**: 3.10+
- **ОС**: macOS/Linux/Windows
- **Зависимости**: только стандартная библиотека (`socket`)

### Установка зависимостей
Рекомендуется использовать виртуальное окружение.

macOS/Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
# или
make deps
```

Windows (PowerShell):
```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Быстрый старт (с нуля)
1) Создайте виртуальное окружение (рекомендуется):
   - macOS/Linux:
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```
   - Windows (PowerShell):
     ```powershell
     py -3 -m venv .venv
     .venv\Scripts\Activate.ps1
     ```
2) Установите зависимости (см. выше), затем запустите сервер:
   ```bash
   make run-server
   # или
   python -m app.server_main
   ```
3) В двух других терминалах (и с активированным тем же venv) запустите клиентов:
   ```bash
   make run-client
   # или
   python -m app.client_main
   ```
4) Вводите ходы как `row col` (через пробел), где `row` и `col` ∈ {0,1,2}. Пример: `1 2`.

### Конфигурация
Значения по умолчанию заданы в коде:
- Сервер/клиент используют `localhost:8080` по умолчанию в коде модулей `app.*`.
- Чтобы изменить адрес/порт, отредактируйте параметры в `app/server_main.py` и `app/client_main.py`.

Через переменные окружения (рекомендуется):
- Поддерживаются `TTT_HOST` и `TTT_PORT` (используется `python-dotenv`, можно хранить в `.env`).
- Пример `.env` (можно скопировать `example.env`):
  ```env
  TTT_HOST=0.0.0.0
  TTT_PORT=9000
  ```
  Запустите так же, как обычно — переменные будут подхвачены автоматически.

### Протокол обмена (сокеты, строки с переводом строки)
- Клиент → Сервер: строка `"row col"` (например, `"0 2"`).
- Сервер → Клиент:
  - `Symbol:X|O` — символ подключившегося клиента
  - `Turn:X|O` — чей сейчас ход
  - `Board[...json...]` — актуальная доска
  - `Draw` — ничья, затем следует `NewGame[...]` и новый `Turn:X`
  - `Player N wins!` — победа; затем `NewGame[...]` и новый `Turn:X`
  - `Invalid` — неверный формат/ход
  - `Wait` — не ваш ход
  - `ServerShutdown` — сервер завершает работу

### Структура проекта
```
.
├── app/
│   ├── client_main.py   # точка входа клиента
│   └── server_main.py   # точка входа сервера
├── adapters/
│   └── protocol.py      # протокол сообщений и хелперы
├── domain/
│   ├── board.py         # чистая логика доски
│   └── game.py          # логика партии/очереди ходов
├── tests/               # pytest юнит‑тесты
├── Makefile             # удобные команды
├── pyproject.toml       # конфиги black/ruff/pytest
├── LICENSE              # лицензия MIT
└── README.md
```

### Тесты
- Установка инструментов: см. раздел «Установка зависимостей».
- Юнит‑тесты и покрытие:
  ```bash
  pytest --cov=domain --cov=adapters --cov-report=term-missing
  ```
- Интеграционные тесты (e2e сервер+клиенты):
  ```bash
  pytest tests/test_integration_e2e.py -q
  ```
  Тест поднимает сервер в отдельном потоке, подключает двух клиентов, проверяет
  стартовые сообщения (`Symbol/Board/Turn`), рассылку доски после ходов, корректный `Turn`,
  и мягкую остановку сервера.

### Отладка и частые ошибки
- `pip: command not found` / `pytest: command not found` → активируйте venv (`source .venv/bin/activate`).
- `externally-managed-environment` (PEP 668) → используйте venv (см. «Установка зависимостей»).
- Адрес занят: `OSError: Address already in use` → завершите предыдущий сервер/смените порт.
- Нет соединения: `ConnectionRefusedError` → запустите сервер, проверьте хост/порт.
- Брандмауэр: разрешите входящие соединения для Python, если требуется.
- Неверный ввод: строго `row col` (через пробел), обе координаты 0–2.

### Качество кода
Рекомендуемые инструменты:
```bash
pip install black ruff
black .
ruff check .
```

### Лицензия
Дамир, MIT.
