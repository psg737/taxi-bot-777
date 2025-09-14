"""
Скрипт подготовки проекта для деплоя на GitHub Pages
"""

import os
import shutil
import json
from pathlib import Path

def create_github_package():
    """Создание пакета для GitHub Pages"""
    print("🚀 Подготовка проекта для GitHub Pages...")
    
    # Создаем папку для GitHub деплоя
    github_dir = Path("docs")  # GitHub Pages использует папку docs
    if github_dir.exists():
        shutil.rmtree(github_dir)
    github_dir.mkdir()
    
    # Копируем статичные файлы
    print("📋 Копирование файлов для GitHub Pages...")
    
    # Основные файлы для GitHub Pages
    files_to_copy = [
        ("webapp/github_index.html", "index.html"),
        ("webapp/github_app.js", "app.js"),
    ]
    
    for src, dst in files_to_copy:
        src_path = Path(src)
        dst_path = github_dir / dst
        
        if src_path.exists():
            shutil.copy2(src_path, dst_path)
            print(f"  ✅ {src} -> docs/{dst}")
        else:
            print(f"  ⚠️  {src} не найден")
    
    # Создаем специальные файлы для GitHub
    create_github_files(github_dir)
    
    print(f"\n✅ Пакет готов в папке: {github_dir}")
    print("📁 Готово для GitHub Pages!")

def create_github_files(github_dir):
    """Создание специальных файлов для GitHub"""
    
    # README.md с инструкциями
    readme_content = """# 🚖 Telegram Taxi Bot Mini App

Современное веб-приложение для заказа такси в Telegram.

## 📱 Демо

🔗 **[Попробовать Mini App](https://username.github.io/repository-name/)**

## 🌟 Особенности

- 🗺️ **Интерактивная карта** на базе OpenStreetMap
- 📍 **Выбор точек** на карте или ввод адресов
- 🚗 **Типы автомобилей** (Эконом, Бизнес, Премиум)
- 💰 **Расчет стоимости** в реальном времени
- 📱 **Telegram Mini App** integration

## 🛠️ Технологии

- **Frontend**: HTML5, CSS3, JavaScript
- **Карты**: OpenStreetMap + Leaflet.js
- **Геокодирование**: Nominatim API
- **Маршруты**: OSRM API
- **Хостинг**: GitHub Pages

## 🚀 Использование

1. Откройте Telegram бота
2. Нажмите `/order`
3. Выберите точки на карте
4. Рассчитайте маршрут
5. Подтвердите заказ

## 📦 Установка

```bash
git clone https://github.com/username/taxi-bot
cd taxi-bot
```

## 🌐 Деплой

Автоматический деплой через GitHub Actions при push в main.

---

🎉 **Создано с ❤️ для удобного заказа такси в Telegram!**
"""
    
    with open(github_dir / "README.md", "w", encoding="utf-8") as f:
        f.write(readme_content)
    print("  ✅ Создан README.md")
    
    # _config.yml для GitHub Pages
    config_content = """title: Telegram Taxi Bot
description: Mini App для заказа такси в Telegram
theme: jekyll-theme-minimal
plugins:
  - jekyll-sitemap
  - jekyll-feed

# GitHub Pages настройки
baseurl: ""
url: "https://username.github.io"

# Исключаем из сборки
exclude:
  - README.md
  - Gemfile
  - Gemfile.lock
"""
    
    with open(github_dir / "_config.yml", "w", encoding="utf-8") as f:
        f.write(config_content)
    print("  ✅ Создан _config.yml")
    
    # package.json для зависимостей (опционально)
    package_json = {
        "name": "telegram-taxi-bot",
        "version": "1.0.0",
        "description": "Telegram Mini App для заказа такси",
        "main": "index.html",
        "scripts": {
            "start": "python -m http.server 8000",
            "build": "echo 'Static site - no build needed'"
        },
        "keywords": ["telegram", "bot", "taxi", "miniapp", "javascript"],
        "author": "Your Name",
        "license": "MIT",
        "dependencies": {},
        "devDependencies": {}
    }
    
    with open(github_dir / "package.json", "w", encoding="utf-8") as f:
        json.dump(package_json, f, indent=2, ensure_ascii=False)
    print("  ✅ Создан package.json")

def create_github_repo_files():
    """Создание файлов для GitHub репозитория"""
    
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
pip-log.txt
pip-delete-this-directory.txt
.tox/
.coverage
.pytest_cache/
*.egg-info/
.installed.cfg
*.egg

# OS
.DS_Store
.DS_Store?
._*
.Spotlight-V100
.Trashes
ehthumbs.db
Thumbs.db

# IDE
.vscode/
.idea/
*.swp
*.swo

# Logs
*.log
npm-debug.log*

# Environment
.env
.env.local
.env.production

# Build
dist/
build/
deploy_package/

# Database
*.db
*.sqlite
"""
    
    with open(".gitignore", "w", encoding="utf-8") as f:
        f.write(gitignore_content)
    print("  ✅ Создан .gitignore")
    
    # GitHub issue template
    issue_dir = Path(".github/ISSUE_TEMPLATE")
    issue_dir.mkdir(parents=True, exist_ok=True)
    
    bug_template = """---
name: Сообщение об ошибке
about: Создайте отчет об ошибке
title: '[BUG] '
labels: 'bug'
assignees: ''
---

**Описание ошибки**
Краткое описание проблемы.

**Шаги для воспроизведения**
1. Перейти в '...'
2. Нажать на '....'
3. Прокрутить вниз до '....'
4. Увидеть ошибку

**Ожидаемое поведение**
Что должно было произойти.

**Скриншоты**
При необходимости добавьте скриншоты.

**Дополнительная информация**
- Браузер: [например, Chrome, Safari]
- Версия: [например, 22]
- Устройство: [например, iPhone 12]
"""
    
    with open(issue_dir / "bug_report.md", "w", encoding="utf-8") as f:
        f.write(bug_template)
    print("  ✅ Создан шаблон issue")

def update_telegram_bot_url():
    """Обновление URL в Telegram боте"""
    print("\n🔧 Обновление URL для GitHub Pages...")
    
    github_username = input("👤 Введите ваш GitHub username: ")
    repo_name = input("📁 Введите название репозитория: ")
    
    github_url = f"https://{github_username}.github.io/{repo_name}"
    
    # Обновляем main.py
    try:
        with open("main.py", "r", encoding="utf-8") as f:
            content = f.read()
        
        # Заменяем localhost на GitHub Pages URL
        old_url = "http://localhost:5000"
        if old_url in content:
            content = content.replace(old_url, github_url)
            
            with open("main.py", "w", encoding="utf-8") as f:
                f.write(content)
            
            print(f"✅ URL обновлен в main.py: {github_url}")
        else:
            print("⚠️  URL для замены не найден в main.py")
    
    except FileNotFoundError:
        print("⚠️  main.py не найден")
    
    # Обновляем конфигурацию GitHub Pages
    docs_config = Path("docs/_config.yml")
    if docs_config.exists():
        with open(docs_config, "r", encoding="utf-8") as f:
            config_content = f.read()
        
        config_content = config_content.replace("username.github.io", f"{github_username}.github.io")
        config_content = config_content.replace('baseurl: ""', f'baseurl: "/{repo_name}"')
        
        with open(docs_config, "w", encoding="utf-8") as f:
            f.write(config_content)
        
        print(f"✅ Конфигурация GitHub Pages обновлена")
    
    return github_url

def main():
    """Главная функция"""
    print("🚀 Подготовка проекта для GitHub Pages")
    print("=" * 50)
    
    # Проверяем что мы в правильной папке
    if not Path("main.py").exists():
        print("❌ Запустите скрипт из корня проекта (где находится main.py)")
        return
    
    # Создаем пакет для GitHub
    create_github_package()
    
    # Создаем файлы для репозитория
    create_github_repo_files()
    
    # Обновляем URL
    github_url = update_telegram_bot_url()
    
    print("\n" + "=" * 50)
    print("🎉 Подготовка завершена!")
    print("\n📋 Следующие шаги:")
    print("1. Создайте репозиторий на GitHub")
    print("2. Загрузите все файлы:")
    print("   git init")
    print("   git add .")
    print("   git commit -m 'Initial commit'")
    print("   git remote add origin https://github.com/username/repo.git")
    print("   git push -u origin main")
    print("3. Включите GitHub Pages в настройках репозитория")
    print("4. Выберите источник: 'Deploy from branch' -> 'docs/'")
    print(f"5. Mini App будет доступен по адресу: {github_url}")
    print("\n🤖 Обновите токен бота и протестируйте!")

if __name__ == "__main__":
    main()