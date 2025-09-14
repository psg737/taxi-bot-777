# 🚀 Деплой на GitHub Pages

## ✅ Преимущества GitHub для Telegram Mini App

- 🆓 **Бесплатно** - GitHub Pages бесплатен
- 🌐 **HTTPS** - автоматический SSL сертификат
- ⚡ **Статичное приложение** - быстрая загрузка
- 🔄 **Auto Deploy** - автоматический деплой при push
- 📱 **Мобильная оптимизация** - отлично работает в Telegram

## 🚀 Быстрый старт

### 1. Подготовьте проект:
```bash
python prepare_for_github.py
```

### 2. Создайте репозиторий на GitHub:
- Перейдите на GitHub.com
- Нажмите "New repository"
- Назовите репозиторий (например: `taxi-bot`)

### 3. Загрузите код:
```bash
git init
git add .
git commit -m "🚖 Telegram Taxi Mini App"
git remote add origin https://github.com/ВАШ_USERNAME/taxi-bot.git
git push -u origin main
```

### 4. Включите GitHub Pages:
- Перейдите в Settings репозитория
- Найдите раздел "Pages"
- Выберите источник: **"Deploy from a branch"**
- Выберите ветку: **"main"**
- Выберите папку: **"/docs"**
- Нажмите "Save"

### 5. Получите URL:
GitHub покажет URL вида: `https://ваш-username.github.io/taxi-bot/`

### 6. Обновите бота:
В файле `main.py` замените:
```python
web_app = WebAppInfo(url="https://ваш-username.github.io/taxi-bot/")
```

## 🎯 Что получится

✅ **Mini App** работает на GitHub Pages с HTTPS  
✅ **Интерактивная карта** OpenStreetMap + Leaflet  
✅ **Геокодирование** через Nominatim API  
✅ **Маршруты** через OSRM API  
✅ **Автоматический деплой** при каждом push  
✅ **Мобильная оптимизация** для Telegram  

## 🔧 Дополнительные возможности

### Кастомный домен (опционально):
1. Купите домен
2. В настройках GitHub Pages укажите домен
3. Создайте файл `docs/CNAME` с вашим доменом

### GitHub Actions (автоматически):
Файл `.github/workflows/deploy.yml` уже создан для автодеплоя.

## 🐛 Устранение проблем

**Проблема:** Pages не работает  
**Решение:** Проверьте что выбрана папка `/docs`

**Проблема:** Mini App не открывается  
**Решение:** Убедитесь что URL обновлен в main.py

**Проблема:** Карта не загружается  
**Решение:** Проверьте HTTPS - GitHub Pages автоматически использует HTTPS

## 📱 Тестирование

1. Откройте URL в браузере
2. Проверьте что карта загружается
3. Протестируйте выбор точек
4. Проверьте расчет маршрута
5. Протестируйте в Telegram боте

---

🎉 **Готово! Ваш Mini App работает на GitHub Pages!**