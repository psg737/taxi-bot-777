@echo off
echo ===================================
echo Установка Python и зависимостей
echo ===================================

echo.
echo Попытка 1: Проверка текущего Python...
python --version >nul 2>&1
if errorlevel 1 (
    echo Python не найден или не работает корректно
    goto :install_python
) else (
    echo Python найден, проверяем pip...
    python -m pip --version >nul 2>&1
    if errorlevel 1 (
        echo pip не работает, переустанавливаем Python...
        goto :install_python
    ) else (
        echo Python и pip работают, устанавливаем зависимости...
        goto :install_deps
    )
)

:install_python
echo.
echo Скачивание и установка Python...
echo Открываем страницу загрузки Python...
start https://python.org/downloads/

echo.
echo ИНСТРУКЦИЯ ПО УСТАНОВКЕ:
echo 1. Скачайте Python 3.11+ с открывшейся страницы
echo 2. При установке ОБЯЗАТЕЛЬНО поставьте галочку "Add Python to PATH"
echo 3. После установки перезапустите эту программу
echo.
pause
exit /b 1

:install_deps
echo.
echo Обновляем pip...
python -m pip install --upgrade pip

echo.
echo Устанавливаем зависимости Telegram бота...
python -m pip install python-telegram-bot==20.7
python -m pip install python-dotenv==1.0.0
python -m pip install aiohttp==3.9.1
python -m pip install requests==2.31.0

echo.
echo ===================================
echo Установка завершена!
echo ===================================
echo.
echo Ваш токен бота: 8427558662:AAFWYBgy5pbrK44nQDgASjnh1rk2oEeQexg
echo Ваш Admin ID: 394085741
echo.
echo Теперь можете запустить бота:
echo python main.py
echo.
echo Или используйте:
echo .\start_bot.bat
echo.
pause