# Пульт охраны банка

## Как получить проект для тестирования

Установите Git и откройте PowerShell. Команды ниже создадут папку `Devman-test` на рабочем столе. Если уже скачали репозиторий, переходите к [установке](#как-установить).

```powershell
cd ~/Desktop
git clone --filter=blob:none --no-checkout https://github.com/Kwaaargh/Devman.git Devman-test
cd Devman-test
git sparse-checkout set --no-cone '/django/security_panel_lesson1/'
git checkout
```

## Что делает скрипт

Консольный скрипт подключается к базе PostgreSQL через Django ORM. Показывает, сколько пропусков зарегистрировано в банке и сколько из них активны.

Скрипт также выводит часть списка владельцев и данные одного случайного пропуска — имя владельца, код, время последнего сохранения и статус. Он только читает данные.

## Как установить

Проект проверен на Windows с Python 3.14. В том же окне PowerShell перейдите из корня репозитория в папку урока.

```powershell
cd .\django\security_panel_lesson1
```

Создайте виртуальное окружение, активируйте его и установите зависимости. Если папка `.venv` уже есть, пропустите первую команду.

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### Настройка подключения

Перейдите в папку скрипта. Если у вас ещё нет файла `.env`, создайте его из [примера](./django-orm-watching-storage-part-1-master-clone/.env.example).

```powershell
cd .\django-orm-watching-storage-part-1-master-clone
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Откройте `.env` в редакторе и заполните переменные в формате `ИМЯ=значение`.

| Переменная | Что указать |
|---|---|
| `DB_ENGINE` | Драйвер Django для PostgreSQL — `django.db.backends.postgresql` |
| `DB_HOST` | Адрес сервера PostgreSQL |
| `DB_PORT` | Порт сервера |
| `DB_NAME` | Имя базы данных |
| `DB_USER` | Имя пользователя с правом чтения базы |
| `DB_PASSWORD` | Пароль этого пользователя |
| `SECRET_KEY` | Секретный ключ Django |

При запуске `settings.py` загружает переменные из `.env` с помощью `python-dotenv`. Не публикуйте файл с паролем и ключом.

## Как запустить

Из папки с `main.py` при активированном виртуальном окружении выполните команду в PowerShell.

```powershell
python main.py
```

При успешном подключении к учебной базе первая строка вывода выглядит так:

```text
Количество пропусков: 100


<QuerySet [<Passcard: User 01>, <Passcard: User 02>, <Passcard: User 03>, <Passcard: User 04>, <Passcard: User 05 (inactive)>, <Passcard: User 06>, <Passcard: User 07>, <Passcard: User 08>, <Passcard: User 09>, <Passcard: User 10>, <Passcard: User 11>, <Passcard: User 12>, <Passcard: User 13>, <Passcard: User 14 (inactive)>, <Passcard: User 15>, <Passcard: User 16>, <Passcard: User 17>, <Passcard: User 18>, <Passcard: User 19>, <Passcard: User 20>, '...(remaining elements truncated)...']>


owner_name: User 12
passcode: 00000000-0000-4000-8000-000000000000
created_at: 2025-01-01 12:00:00+00:00
is_active: True


Всего пропусков: xxx
Активных пропусков: xxx
```

Отчёт показывает случайный пропуск, общее количество пропусков и количество активных пропусков.

## Цель проекта

Проект создан в рамках курса [Devman](https://dvmn.org/modules/django-orm/lesson/watching-storage-part1/). Цель урока — научиться подключаться к PostgreSQL, получать и фильтровать данные с помощью Django ORM.
