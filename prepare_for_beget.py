"""
Скрипт подготовки проекта для деплоя на Beget.com
"""

import os
import shutil
import zipfile
from pathlib import Path

def create_deployment_package():
    """Создание пакета для деплоя"""
    print("📦 Подготовка пакета для деплоя на Beget.com...")
    
    # Создаем папку для деплоя
    deploy_dir = Path("deploy_package")
    if deploy_dir.exists():
        shutil.rmtree(deploy_dir)
    deploy_dir.mkdir()
    
    # Список файлов для копирования
    files_to_copy = [
        ("beget_app.py", "app.py"),  # Главный файл приложения
        ("main.py", "main.py"),
        ("config/settings.py", "config/settings.py"),
        ("database/models.py", "database/models.py"),
        ("handlers/registration.py", "handlers/registration.py"),
        ("utils/helpers.py", "utils/helpers.py"),
        ("webapp/index.html", "webapp/index.html"),
        ("webapp/app.js", "webapp/app.js"),
        (".env", ".env"),
        ("requirements.txt", "requirements.txt")
    ]
    
    # Копируем файлы
    print("📋 Копирование файлов...")
    for src, dst in files_to_copy:
        src_path = Path(src)
        dst_path = deploy_dir / dst
        
        if src_path.exists():
            # Создаем директорию если нужно
            dst_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src_path, dst_path)
            print(f"  ✅ {src} -> {dst}")
        else:
            print(f"  ⚠️  {src} не найден")
    
    # Создаем специальные файлы для Beget
    create_beget_files(deploy_dir)
    
    # Создаем архив
    create_zip_archive(deploy_dir)
    
    print(f"\n✅ Пакет готов в папке: {deploy_dir}")
    print("📁 Файлы готовы для загрузки на Beget!")

def create_beget_files(deploy_dir):
    """Создание специальных файлов для Beget"""
    
    # .htaccess для правильной работы Python приложения
    htaccess_content = """RewriteEngine On
RewriteCond %{REQUEST_FILENAME} !-f
RewriteCond %{REQUEST_FILENAME} !-d
RewriteRule ^(.*)$ app.py/$1 [QSA,L]
"""
    
    with open(deploy_dir / ".htaccess", "w", encoding="utf-8") as f:
        f.write(htaccess_content)
    print("  ✅ Создан .htaccess")
    
    # passenger_wsgi.py для Beget
    passenger_content = """import sys
import os

# Добавляем путь к проекту
sys.path.insert(0, os.path.dirname(__file__))

# Импортируем приложение
from app import app as application

if __name__ == "__main__":
    application.run()
"""
    
    with open(deploy_dir / "passenger_wsgi.py", "w", encoding="utf-8") as f:
        f.write(passenger_content)
    print("  ✅ Создан passenger_wsgi.py")
    
    # Инструкция по деплою
    readme_content = """# 🚀 Деплой на Beget.com

## 📋 Что загружать:

1. **Загрузите все файлы** из этой папки в корень вашего сайта на Beget
2. **Настройте Python** в панели управления Beget:
   - Версия: Python 3.8+
   - Путь к приложению: passenger_wsgi.py
   - Точка входа: application

## 🔧 После загрузки:

1. **Установите зависимости** через SSH:
   ```bash
   pip install -r requirements.txt
   ```

2. **Настройте переменные окружения** в .env:
   ```
   BOT_TOKEN=ваш_токен
   ADMIN_ID=ваш_id
   WEBHOOK_DOMAIN=ваш_домен.beget.tech
   ```

3. **Установите webhook**:
   Перейдите на: https://ваш_домен.beget.tech/setwebhook

## 🎯 Тестирование:

- Mini App: https://ваш_домен.beget.tech/
- Здоровье: https://ваш_домен.beget.tech/health
- Webhook: https://ваш_домен.beget.tech/setwebhook

## 📱 В Telegram боте:

Обновите URL в main.py:
```python
web_app = WebAppInfo(url="https://ваш_домен.beget.tech")
```

---
✅ **Готово! Ваш Mini App будет работать на Beget!**
"""
    
    with open(deploy_dir / "README_DEPLOY.md", "w", encoding="utf-8") as f:
        f.write(readme_content)
    print("  ✅ Создана инструкция README_DEPLOY.md")

def create_zip_archive(deploy_dir):
    """Создание ZIP архива для удобной загрузки"""
    zip_path = "taxi_bot_beget.zip"
    
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        for file_path in deploy_dir.rglob('*'):
            if file_path.is_file():
                arcname = file_path.relative_to(deploy_dir)
                zipf.write(file_path, arcname)
    
    print(f"  ✅ Создан архив: {zip_path}")

def update_main_py_url():
    """Обновление URL в main.py для продакшена"""
    print("\n🔧 Хотите обновить URL в main.py для Beget? (y/n): ", end="")
    response = input().lower()
    
    if response in ['y', 'yes', 'да', 'д']:
        domain = input("🌐 Введите ваш домен на Beget (например: mydomain.beget.tech): ")
        
        # Читаем main.py
        with open("main.py", "r", encoding="utf-8") as f:
            content = f.read()
        
        # Заменяем localhost на домен Beget
        old_url = "http://localhost:5000"
        new_url = f"https://{domain}"
        
        if old_url in content:
            content = content.replace(old_url, new_url)
            
            # Записываем обновленный файл
            with open("main.py", "w", encoding="utf-8") as f:
                f.write(content)
            
            print(f"✅ URL обновлен: {new_url}")
        else:
            print("⚠️  URL для замены не найден в main.py")

def main():
    """Главная функция"""
    print("🚀 Подготовка проекта для Beget.com")
    print("=" * 50)
    
    # Проверяем что мы в правильной папке
    if not Path("main.py").exists():
        print("❌ Запустите скрипт из корня проекта (где находится main.py)")
        return
    
    # Создаем пакет
    create_deployment_package()
    
    # Предлагаем обновить URL
    update_main_py_url()
    
    print("\n" + "=" * 50)
    print("🎉 Подготовка завершена!")
    print("\n📋 Следующие шаги:")
    print("1. Загрузите файлы из папки deploy_package на Beget")
    print("2. Настройте Python приложение в панели Beget")
    print("3. Установите зависимости через SSH")
    print("4. Настройте webhook: /setwebhook")
    print("5. Протестируйте Mini App в Telegram!")
    print("\n📖 Подробная инструкция в файле: deploy_package/README_DEPLOY.md")

if __name__ == "__main__":
    main()