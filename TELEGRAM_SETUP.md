# 📱 Настройка Mini App для работы в Telegram

## 🚨 Проблема
Mini App работает на `http://localhost:5000`, но не доступен с мобильного телефона, потому что localhost недоступен извне.

## ✅ Решения

### 🌐 Вариант 1: ngrok (Рекомендуется)

**1. Скачайте ngrok:**
- Перейдите на https://ngrok.com/download
- Скачайте версию для Windows
- Распакуйте в папку проекта

**2. Зарегистрируйтесь:**
- Создайте аккаунт на ngrok.com (бесплатно)
- Получите токен авторизации

**3. Настройте ngrok:**
```bash
# Установите токен (замените YOUR_TOKEN)
ngrok config add-authtoken YOUR_TOKEN
```

**4. Запустите ngrok:**
```bash
# В новом терминале
ngrok http 5000
```

**5. Скопируйте HTTPS URL:**
Ngrok покажет что-то вроде: `https://abc123.ngrok.io`

**6. Обновите main.py:**
Найдите строку:
```python
web_app = WebAppInfo(url="http://localhost:5000")
```

Замените на:
```python
web_app = WebAppInfo(url="https://abc123.ngrok.io")
```

### 🚀 Вариант 2: Автоматическая настройка

Запустите наш скрипт:
```bash
python setup_with_ngrok.py
```

Он автоматически:
- Скачает ngrok
- Запустит туннель
- Обновит URL в боте
- Запустит все сервисы

### 🌍 Вариант 3: Облачный хостинг

**Heroku (бесплатно):**
1. Создайте аккаунт на heroku.com
2. Установите Heroku CLI
3. Деплойте проект:

```bash
# Создание Procfile
echo "web: python webapp_server.py" > Procfile

# Инициализация git
git init
git add .
git commit -m "Initial commit"

# Создание приложения Heroku
heroku create your-taxi-app

# Деплой
git push heroku main
```

**Другие варианты:**
- Railway.app
- Render.com  
- PythonAnywhere
- DigitalOcean App Platform

## 🔧 После настройки

1. **Остановите старого бота:**
```bash
# Остановите все процессы Python
Get-Process python | Stop-Process -Force
```

2. **Запустите обновленного бота:**
```bash
python main.py
```

3. **Протестируйте в Telegram:**
- Отправьте `/order` боту
- Нажмите "🚖 Открыть карту заказа"
- Mini App должно открыться на телефоне!

## 🐛 Устранение проблем

**Проблема:** "Failed to load"
- **Решение:** Проверьте что HTTPS URL доступен в браузере

**Проблема:** ngrok не работает
- **Решение:** Убедитесь что установлен токен авторизации

**Проблема:** Бот не отвечает
- **Решение:** Проверьте что URL в коде обновлен

## 💡 Полезные команды

```bash
# Проверка ngrok туннелей
curl http://localhost:4040/api/tunnels

# Проверка веб-сервера
curl http://localhost:5000

# Просмотр логов бота
python main.py 2>&1 | tee bot.log
```

---

🎉 **После настройки ваш Mini App будет доступен в Telegram на мобильном телефоне!**