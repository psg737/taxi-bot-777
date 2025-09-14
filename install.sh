#!/bin/bash

echo "==================================="
echo "Установка зависимостей для Telegram бота такси"
echo "==================================="

echo ""
echo "Установка Python пакетов..."
pip install -r requirements.txt

echo ""
echo "Проверка установки..."
python3 -c "import telegram; print('✅ python-telegram-bot установлен успешно')"

echo ""
echo "==================================="
echo "Установка завершена!"
echo "==================================="
echo ""
echo "Следующие шаги:"
echo "1. Скопируйте .env.example в .env"
echo "2. Отредактируйте .env файл с вашими данными"
echo "3. Запустите бота: python3 main.py"
echo ""