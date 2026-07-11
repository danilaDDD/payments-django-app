# ДДС — веб-сервис для управления движением денежных средств

Django-приложение для учёта поступлений и списаний денежных средств: записи ДДС,
фильтрация по дате/статусу/типу/категории/подкатегории, управление справочниками
(статусы, типы, категории, подкатегории) с зависимостями между ними.

## Стек

- Python 3.10+
- Django 4.2
- PostgreSQL
- psycopg 3

## Установка зависимостей

```bash
python3 -m venv env
source env/bin/activate        # Windows: env\Scripts\activate
pip install -r requirements.txt
```

## Настройка базы данных

Создайте базу и пользователя в PostgreSQL, например:

```sql
CREATE DATABASE payments_django_db;
CREATE USER pyuser WITH PASSWORD 'your-password';
GRANT ALL PRIVILEGES ON DATABASE payments_django_db TO pyuser;
```

Настройки проекта читаются из файла `secret/secret.json` (в репозиторий не
попадает, см. `.gitignore`). Создайте его на основе примера ниже:

```bash
mkdir -p secret
cat > secret/secret.json <<'EOF'
{
    "SECRET_KEY": "замените-на-случайную-строку",
    "DEBUG": true,
    "DB_NAME": "payments_django_db",
    "DB_USER": "pyuser",
    "DB_PASSWORD": "your-password",
    "DB_HOST": "localhost",
    "DB_PORT": "5432"
}
EOF
```

## Запуск проекта

```bash
python manage.py migrate
python manage.py createsuperuser   # для входа в /admin и в само приложение
python manage.py runserver
```

Приложение будет доступно по адресу http://127.0.0.1:8000/.

- `/` — список записей ДДС с фильтрами
- `/records/create/` — создание записи
- `/dictionaries/` — управление справочниками (статусы, типы, категории, подкатегории)
- `/admin/` — стандартная админ-панель Django
- `/register/`, `/login/`, `/logout/` — регистрация и авторизация