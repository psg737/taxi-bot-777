"""
Автоматизированный запуск с ngrok для доступа из Telegram
"""

import subprocess
import time
import json
import requests
import threading
import sys
import os

def check_ngrok_installed():
    """Проверка установки ngrok"""
    try:
        result = subprocess.run(['ngrok', 'version'], capture_output=True, text=True)
        if result.returncode == 0:
            print(f"✅ ngrok установлен: {result.stdout.strip()}")
            return True
    except FileNotFoundError:
        pass
    
    print("❌ ngrok не найден")
    return False

def download_ngrok():
    """Скачивание ngrok"""
    print("📥 Скачивание ngrok...")
    try:
        # URL для Windows 64-bit
        url = "https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-windows-amd64.zip"
        
        print("Скачивание ngrok.zip...")
        subprocess.run(['powershell', '-Command', 
                       f'Invoke-WebRequest -Uri "{url}" -OutFile "ngrok.zip"'], 
                      check=True)
        
        print("Распаковка...")
        subprocess.run(['powershell', '-Command', 
                       'Expand-Archive ngrok.zip -DestinationPath . -Force'], 
                      check=True)
        
        # Удаляем архив
        if os.path.exists('ngrok.zip'):
            os.remove('ngrok.zip')
        
        print("✅ ngrok успешно скачан")
        return True
        
    except Exception as e:
        print(f"❌ Ошибка скачивания ngrok: {e}")
        return False

def get_ngrok_url():
    """Получение публичного URL от ngrok"""
    try:
        time.sleep(3)  # Ждем запуска ngrok
        response = requests.get('http://localhost:4040/api/tunnels', timeout=10)
        tunnels = response.json()
        
        for tunnel in tunnels.get('tunnels', []):
            if tunnel.get('proto') == 'https':
                url = tunnel.get('public_url')
                print(f"🌐 Публичный URL: {url}")
                return url
        
        print("❌ HTTPS туннель не найден")
        return None
        
    except Exception as e:
        print(f"❌ Ошибка получения URL: {e}")
        return None

def update_bot_url(ngrok_url):
    """Обновление URL в коде бота"""
    try:
        # Читаем файл main.py
        with open('main.py', 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Заменяем localhost на ngrok URL
        old_url = 'http://localhost:5000'
        new_content = content.replace(old_url, ngrok_url)
        
        # Записываем обновленный файл
        with open('main.py', 'w', encoding='utf-8') as f:
            f.write(new_content)
        
        print(f"✅ URL в боте обновлен: {ngrok_url}")
        return True
        
    except Exception as e:
        print(f"❌ Ошибка обновления бота: {e}")
        return False

def run_ngrok():
    """Запуск ngrok"""
    print("🚀 Запуск ngrok...")
    try:
        # Используем ngrok.exe если он в текущей папке
        ngrok_cmd = './ngrok.exe' if os.path.exists('./ngrok.exe') else 'ngrok'
        subprocess.run([ngrok_cmd, 'http', '5000'], check=False)
    except Exception as e:
        print(f"❌ Ошибка запуска ngrok: {e}")

def run_services():
    """Запуск основных сервисов"""
    print("🤖 Запуск сервисов...")
    try:
        subprocess.run([sys.executable, "start_services.py"], check=False)
    except Exception as e:
        print(f"❌ Ошибка запуска сервисов: {e}")

def main():
    """Главная функция"""
    print("🚀 Настройка Telegram Mini App с ngrok")
    print("=" * 50)
    
    # Проверяем ngrok
    if not check_ngrok_installed():
        print("\n📦 Установка ngrok...")
        if not download_ngrok():
            print("❌ Не удалось установить ngrok")
            print("💡 Установите вручную с https://ngrok.com/download")
            return
    
    print("\n⚠️  ВАЖНО: Убедитесь что у вас есть аккаунт на ngrok.com")
    print("⚠️  И выполните: ngrok config add-authtoken YOUR_TOKEN")
    input("\n📌 Нажмите Enter когда будете готовы...")
    
    # Запускаем ngrok в отдельном потоке
    ngrok_thread = threading.Thread(target=run_ngrok, daemon=True)
    ngrok_thread.start()
    
    # Получаем URL
    print("\n⏳ Ожидание запуска ngrok...")
    ngrok_url = None
    for i in range(10):  # Пытаемся 10 раз
        ngrok_url = get_ngrok_url()
        if ngrok_url:
            break
        time.sleep(2)
        print(f"   Попытка {i+1}/10...")
    
    if not ngrok_url:
        print("❌ Не удалось получить URL от ngrok")
        print("💡 Проверьте что ngrok запущен и авторизован")
        return
    
    # Обновляем URL в боте
    if update_bot_url(ngrok_url):
        print(f"\n✅ Настройка завершена!")
        print(f"🌐 Ваш Mini App доступен по: {ngrok_url}")
        print(f"📱 Теперь бот будет работать в Telegram!")
        
        # Запускаем основные сервисы
        print("\n🚀 Запуск сервисов...")
        time.sleep(2)
        run_services()
    else:
        print("❌ Ошибка настройки. Проверьте файлы.")

if __name__ == "__main__":
    main()