# Изучение методов борьбы с накруткой трафика в социальных сетях

Лабораторная работа по изучению механизмов накрутки просмотров в Telegram и методов их обнаружения и защиты.

## Что внутри

- `bot_simulator.py` - симулятор накрутки просмотров
- `fraud_detector.py` - анализатор для обнаружения накрутки
- `protection_methods.py` - методы защиты от накрутки
- `real_viewer.py` - реальный просмотрщик постов через Telegram API

## Установка

```bash
pip install -r requirements.txt
```

Для реального просмотра постов дополнительно нужен Telethon:
```bash
pip install telethon
```

## Использование

### Симуляция накрутки

```bash
python bot_simulator.py
```

Создает файл `views_data.json` с данными просмотров.

### Анализ накрутки

```bash
python fraud_detector.py
```

Анализирует данные и создает отчет с графиками.

### Тестирование защиты

```bash
python protection_methods.py
```

Демонстрирует работу системы защиты от накрутки.

### Реальный просмотр постов

Для реального просмотра нужно настроить `.env` файл:

```env
TELEGRAM_API_ID=ваш_api_id
TELEGRAM_API_HASH=ваш_api_hash
TELEGRAM_PHONE=+79991234567
TELEGRAM_POST_URL=https://t.me/channel/123
VIEWS_COUNT=10
```

API_ID и API_HASH можно получить на https://my.telegram.org/apps

Затем запустите:
```bash
python real_viewer.py
```

## Структура проекта

```
.
├── bot_simulator.py          # Симулятор накрутки
├── fraud_detector.py        # Детектор накрутки
├── protection_methods.py    # Методы защиты
├── real_viewer.py          # Реальный просмотрщик
├── requirements.txt        # Зависимости
├── env.example            # Пример конфигурации
└── README.md              # Этот файл
```

## Важно

Код создан исключительно в образовательных целях. Реальная накрутка нарушает правила Telegram и может привести к блокировке аккаунта.
