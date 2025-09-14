#!/usr/bin/env python3
"""
Тест работы Python без внешних зависимостей
"""

import sys
import os
import platform

def test_python():
    print("🐍 Тест Python")
    print("=" * 40)
    print(f"Python версия: {sys.version}")
    print(f"Python путь: {sys.executable}")
    print(f"Платформа: {platform.platform()}")
    print(f"Архитектура: {platform.architecture()}")
    print("=" * 40)
    
    # Тест базовых модулей
    modules_to_test = [
        'sqlite3', 'datetime', 'logging', 'asyncio', 
        'json', 'os', 'sys', 'platform'
    ]
    
    print("📦 Проверка базовых модулей:")
    for module in modules_to_test:
        try:
            __import__(module)
            print(f"✅ {module}")
        except ImportError:
            print(f"❌ {module}")
    
    print("=" * 40)
    
    # Тест специфичных для проекта модулей  
    telegram_modules = [
        'telegram', 'telegram.ext', 'dotenv'
    ]
    
    print("📡 Проверка модулей Telegram бота:")
    missing_modules = []
    for module in telegram_modules:
        try:
            __import__(module)
            print(f"✅ {module}")
        except ImportError:
            print(f"❌ {module} - ТРЕБУЕТ УСТАНОВКИ")
            missing_modules.append(module)
    
    print("=" * 40)
    
    if missing_modules:
        print("⚠️  НУЖНО УСТАНОВИТЬ:")
        print("pip install python-telegram-bot python-dotenv")
        print("")
        print("🔧 КОМАНДЫ ДЛЯ УСТАНОВКИ:")
        print("python -m pip install python-telegram-bot==20.7")
        print("python -m pip install python-dotenv==1.0.0")
    else:
        print("✅ Все модули готовы!")
        print("🚀 Можно запускать бота: python main.py")
    
    print("=" * 40)
    
    # Информация о проекте
    print("📋 ИНФОРМАЦИЯ О ПРОЕКТЕ:")
    print(f"Токен бота: 8427558662:AAFWYBgy5pbrK44nQDgASjnh1rk2oEeQexg")
    print(f"Admin ID: 394085741")
    print(f"Рабочая папка: {os.getcwd()}")
    
    # Проверка файлов проекта
    required_files = [
        'main.py', '.env', 'requirements.txt', 
        'database/models.py', 'handlers/registration.py'
    ]
    
    print("\n📁 Проверка файлов проекта:")
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ {file}")
        else:
            print(f"❌ {file}")

if __name__ == "__main__":
    test_python()