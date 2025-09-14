"""
Автоматизированная подготовка для GitHub (без интерактивного ввода)
"""

import os
import shutil
import json
from pathlib import Path

def main():
    """Автоматическая подготовка"""
    print("🚀 Автоматическая подготовка для GitHub Pages")
    print("=" * 50)
    
    # Предустановленные значения
    github_username = "nout"
    repo_name = "taxi-bot-777"
    github_url = f"https://{github_username}.github.io/{repo_name}"
    
    print(f"👤 GitHub username: {github_username}")
    print(f"📁 Репозиторий: {repo_name}")
    print(f"🌐 URL: {github_url}")
    
    # Создаем папку docs
    docs_dir = Path("docs")
    if docs_dir.exists():
        shutil.rmtree(docs_dir)
    docs_dir.mkdir()
    
    # Копируем файлы
    print("\n📋 Копирование файлов...")
    
    # index.html
    shutil.copy2("webapp/github_index.html", "docs/index.html")
    print("  ✅ index.html")
    
    # app.js
    shutil.copy2("webapp/github_app.js", "docs/app.js")
    print("  ✅ app.js")
    
    # README.md
    readme_content = f"""# 🚖 Telegram Taxi Bot Mini App

Современное веб-приложение для заказа такси в Telegram.

## 🌐 Демо

🔗 **[Открыть Mini App]({github_url})**

## 🌟 Особенности

- 🗺️ **Интерактивная карта** OpenStreetMap + Leaflet
- 📍 **Выбор точек** на карте или ввод адресов
- 🚗 **Типы автомобилей** (Эконом, Бизнес, Премиум)
- 💰 **Расчет стоимости** в реальном времени
- 📱 **Telegram Integration**

## 🛠️ Технологии

- HTML5, CSS3, JavaScript
- OpenStreetMap, Leaflet.js
- Nominatim API, OSRM API
- GitHub Pages

## 🚀 Использование

1. Откройте Telegram бота: @YourBotName
2. Нажмите `/order`
3. Выберите точки на карте
4. Рассчитайте маршрут
5. Подтвердите заказ

---

🎉 **Создано для удобного заказа такси в Telegram!**
"""
    
    with open("docs/README.md", "w", encoding="utf-8") as f:
        f.write(readme_content)
    print("  ✅ README.md")
    
    # _config.yml
    config_content = f"""title: Telegram Taxi Bot
description: Mini App для заказа такси в Telegram
baseurl: "/{repo_name}"
url: "https://{github_username}.github.io"
"""
    
    with open("docs/_config.yml", "w", encoding="utf-8") as f:
        f.write(config_content)
    print("  ✅ _config.yml")
    
    # .gitignore
    gitignore_content = """# Python
__pycache__/
*.py[cod]
*.pyo
*.pyd
.Python
env/
venv/
.venv/
*.egg-info/

# OS
.DS_Store
Thumbs.db

# IDE
.vscode/
.idea/
*.swp

# Logs
*.log

# Environment
.env

# Database
*.db
*.sqlite
"""
    
    with open(".gitignore", "w", encoding="utf-8") as f:
        f.write(gitignore_content)
    print("  ✅ .gitignore")
    
    # Обновляем main.py
    try:
        with open("main.py", "r", encoding="utf-8") as f:
            content = f.read()
        
        old_url = "http://localhost:5000"
        if old_url in content:
            content = content.replace(old_url, github_url)
            
            with open("main.py", "w", encoding="utf-8") as f:
                f.write(content)
            
            print(f"  ✅ URL обновлен в main.py: {github_url}")
    except Exception as e:
        print(f"  ⚠️  Ошибка обновления main.py: {e}")
    
    # Создаем инструкцию
    instructions = f"""# 🚀 Инструкция по загрузке на GitHub

## 📋 Что уже готово:
✅ Папка `docs/` с файлами для GitHub Pages
✅ URL обновлен в main.py
✅ Конфигурационные файлы созданы

## 🌐 Ваши данные:
- **GitHub username:** {github_username}
- **Название репозитория:** {repo_name}
- **Mini App URL:** {github_url}

## 📤 Следующие шаги:

### 1. Создайте репозиторий на GitHub:
- Перейдите на https://github.com/new
- Назовите репозиторий: `{repo_name}`
- Сделайте его публичным
- НЕ добавляйте README (у нас уже есть)

### 2. Загрузите код (выполните в терминале):

```bash
git init
git add .
git commit -m "🚖 Telegram Taxi Mini App"
git branch -M main
git remote add origin https://github.com/{github_username}/{repo_name}.git
git push -u origin main
```

### 3. Включите GitHub Pages:
- Откройте Settings репозитория
- Найдите раздел "Pages"
- Source: "Deploy from a branch"
- Branch: "main"
- Folder: "/docs"
- Нажмите "Save"

### 4. Дождитесь деплоя:
GitHub покажет зеленую галочку и URL: {github_url}

### 5. Протестируйте:
- Откройте URL в браузере
- Проверьте что карта работает
- Протестируйте в Telegram боте командой `/order`

---

🎉 **Всё готово для GitHub Pages!**
"""
    
    with open("GITHUB_INSTRUCTIONS.md", "w", encoding="utf-8") as f:
        f.write(instructions)
    
    print("\n" + "=" * 50)
    print("🎉 Подготовка завершена!")
    print(f"🌐 Mini App URL: {github_url}")
    print("📋 Читайте GITHUB_INSTRUCTIONS.md для следующих шагов")
    print("=" * 50)

if __name__ == "__main__":
    main()