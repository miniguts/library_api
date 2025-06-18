# 📚 Library Management API

REST API для управления библиотекой: книги, читатели, выдача и возврат книг. Реализована авторизация библиотекарей через JWT.

---

## 🚀 Как запустить

1. **Создай `.env` файл** в корне проекта:

```
SECRET_KEY=your-secret-key
db_user=postgres
db_password=yourpassword
db_host=localhost
db_port=5432
db_name=library
```

2. **Установи зависимости**:

```bash
pip install -r requirements.txt
```

3. **Прогон миграций Alembic**:

```bash
alembic upgrade head
```

4. **Запусти сервер**:

```bash
python main.py
```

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
