@echo off
echo ===================================
echo Запуск Telegram бота такси
echo ===================================

echo.
echo Проверка Python...
python --version
if errorlevel 1 (
    echo Python не найден! Попробуем python3...
    python3 --version
    if errorlevel 1 (
        echo Python не установлен или не добавлен в PATH!
        echo Установите Python с https://python.org
        pause
        exit /b 1
    ) else (
        echo Используем python3...
        set PYTHON_CMD=python3
    )
) else (
    set PYTHON_CMD=python
)

echo.
echo Установка зависимостей...
%PYTHON_CMD% -m pip install python-telegram-bot==20.7 python-dotenv==1.0.0 aiohttp==3.9.1 requests==2.31.0

echo.
echo Проверка конфигурации...
if not exist .env (
    echo Файл .env не найден! Копируем из примера...
    copy .env.example .env
)

echo.
echo Запуск бота...
%PYTHON_CMD% main.py

pause