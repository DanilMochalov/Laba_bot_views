# Как залить проект в репозиторий

## Быстрая инструкция

### 1. Инициализация Git (если еще не сделано)

```bash
git init
```

### 2. Добавление файлов

```bash
git add .
```

### 3. Первый коммит

```bash
git commit -m "Initial commit: лабораторная работа по накрутке трафика"
```

### 4. Создание репозитория на GitHub

1. Зайди на https://github.com
2. Нажми "New repository"
3. Укажи название (например: `telegram-fraud-detection`)
4. Не добавляй README, .gitignore или лицензию (они уже есть)
5. Нажми "Create repository"

### 5. Подключение к удаленному репозиторию

```bash
git remote add origin https://github.com/твой_username/название_репозитория.git
```

### 6. Отправка в репозиторий

```bash
git branch -M main
git push -u origin main
```

## Если репозиторий уже существует

```bash
git remote add origin https://github.com/твой_username/название_репозитория.git
git branch -M main
git push -u origin main
```

## Проверка

После этого проект будет доступен по адресу:
`https://github.com/твой_username/название_репозитория`

## Важно

- Файл `.env` уже в `.gitignore`, твои секретные данные не попадут в репозиторий
- Файл `views_data.json` тоже игнорируется
- Все готово к публикации

