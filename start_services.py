"""
Скрипт для запуска бота и веб-сервера одновременно
"""

import threading
import time
import subprocess
import sys
import os

def run_telegram_bot():
    """Запуск Telegram бота"""
    print("🤖 Запуск Telegram бота...")
    try:
        subprocess.run([sys.executable, "main.py"], check=True)
    except Exception as e:
        print(f"❌ Ошибка запуска бота: {e}")

def run_web_server():
    """Запуск веб-сервера"""
    print("🌐 Запуск веб-сервера...")
    time.sleep(2)  # Небольшая задержка
    try:
        subprocess.run([sys.executable, "webapp_server.py"], check=True)
    except Exception as e:
        print(f"❌ Ошибка запуска веб-сервера: {e}")

def main():
    """Главная функция"""
    print("🚀 Запуск Taxi Bot с Mini App...")
    print("=" * 50)
    
    # Создаем потоки для запуска сервисов
    bot_thread = threading.Thread(target=run_telegram_bot, daemon=True)
    web_thread = threading.Thread(target=run_web_server, daemon=True)
    
    try:
        # Запускаем веб-сервер первым
        web_thread.start()
        time.sleep(3)
        
        # Затем запускаем бота
        bot_thread.start()
        
        print("\n✅ Сервисы запущены!")
        print("📱 Telegram Bot: Активен")
        print("🌐 Web Server: http://localhost:5000")
        print("\n🔧 Для остановки нажмите Ctrl+C")
        print("=" * 50)
        
        # Ожидаем завершения потоков
        while True:
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n\n🛑 Остановка сервисов...")
        print("👋 До свидания!")
        
    except Exception as e:
        print(f"\n❌ Критическая ошибка: {e}")

if __name__ == "__main__":
    main()