# 📚 Library Management API

REST API для управления библиотекой: книги, читатели, выдача и возврат книг. Реализована авторизация библиотекарей через JWT.

---

## 🐳 Запуск в Docker

```bash
cp .env.example .env      # замените SECRET_KEY и DB_PASSWORD
docker compose up --build
```

Документация API откроется на http://127.0.0.1:8000/docs. Миграции применяются при старте контейнера.

---

## 🚀 Запуск без Docker

Нужны Python 3.11 и запущенный PostgreSQL.

```bash
cp .env.example .env      # укажите доступ к своей базе
pip install -r requirements.txt
alembic upgrade head
python main.py
```

Если база создана старой версией проекта и таблицы в ней уже есть, вместо `alembic upgrade head` один раз выполните `alembic stamp --purge head`.

---

## ✅ Тесты и CI

```bash
python -m pytest
```

Тестам нужен файл `.env`, но не нужен PostgreSQL: они работают на SQLite.

GitHub Actions на каждый push в `main` и pull request проверяет стиль, запускает тесты, применяет миграции к чистой базе, затем собирает и запускает контейнеры.

---

## 🔪 Регистрация первого пользователя

Отправь `POST` запрос на `/auth/register`:

```json
{
  "email": "admin@example.com",
  "password": "123456"
}
```

Затем авторизуйся через `/auth/login` и получи `access_token`. Используй его в заголовке:

```
Authorization: Bearer <твой_токен>
```

---

## 📦 Структура проекта

```
app/
├── models.py        # SQLAlchemy-модели
├── schemas.py       # Pydantic-схемы
├── crud.py          # Логика БД
├── auth.py          # JWT и логин
├── config.py        # Настройки .env
├── database.py      # PostgreSQL engine + get_db
├── utils.py         # Хеширование + JWT
├── routers/         # Роутеры (readers, books, auth)
main.py              # FastAPI app
alembic/             # Alembic миграции
tests/               # Pytest-тесты
```

---

## 🛠️ Схема БД

* **Book**: `title`, `author`, `year`, `isbn`, `copies`
* **Reader**: `name`, `email`
* **BorrowedBook**: `book_id`, `reader_id`, `borrow_date`, `return_date`
* **User**: `email`, `hashed_password`

🔺 BorrowedBook позволяет отслеживать историю и возврат.

---

## 🔍 Реализация бизнес-логики

### ✅ 4.1 Выдача:

* Проверка `copies > 0`
* Проверка: у читателя не больше 3 книг
* `copies -= 1`, создается `BorrowedBook`

### ✅ 4.2 Возврат:

* Проверка: книга была выдана и не возвращена
* `copies += 1`, в запись добавляется `return_date`

### ✅ 4.3 Ограничения:

* Запрет выдачи 4-й книги
* Запрет возврата чужой или уже возвращённой книги

**Сложности**: выбор между хранением состояния в `Book` и логом `BorrowedBook`, решено через комбинированный подход.

---

## 🔐 Аутентификация

* JWT: библиотека `python-jose`
* Пароли: `passlib[bcrypt]`
* Только `/auth/register` и `/auth/login` открыты
* Все остальные маршруты защищены токеном (проверяется в `Depends`)

---

## 🚀 Творческая часть

### 🔹 История читателя

Добавить эндпоинт `/readers/{id}/history`, где можно увидеть все книги, когда и на сколько брались, и когда возвращены.

**Как реализовать:**

* SQL join между `Reader` и `BorrowedBook`
* Pydantic-схема ответа с `title`, `borrow_date`, `return_date`
* Фильтрация по `reader_id`

---
