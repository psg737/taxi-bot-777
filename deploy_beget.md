# 🌐 Деплой на Beget.com

## 📋 Подготовка

### 1. Настройка проекта для деплоя

Создайте файл для продакшн версии:

```python
# production_main.py
import os
from main import TaxiBot

if __name__ == '__main__':
    # Для продакшена отключаем polling и используем webhook
    bot = TaxiBot()
    
    # Если есть переменная PORT (на хостинге), используем webhook
    port = int(os.environ.get('PORT', 5000))
    
    # В противном случае используем polling
    if 'WEBHOOK_URL' in os.environ:
        # Webhook режим для продакшена
        webhook_url = os.environ.get('WEBHOOK_URL')
        bot.application.run_webhook(
            listen="0.0.0.0",
            port=port,
            webhook_url=webhook_url
        )
    else:
        # Polling для разработки
        bot.run()
```

### 2. Обновите webapp_server.py для продакшена:

```python
# В webapp_server.py добавьте в конец:
if __name__ == '__main__':
    # Для Beget используем порт из переменной окружения
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('DEBUG', 'False').lower() == 'true'
    
    app.run(
        host='0.0.0.0', 
        port=port, 
        debug=debug
    )
```

### 3. Создайте requirements.txt для продакшена:

```
python-telegram-bot==20.7
python-dotenv==1.0.0
flask==3.0.0
requests==2.31.0
aiohttp==3.9.1
cryptography==41.0.7
qrcode==7.4.2
Pillow==10.1.0
```

## 🚀 Деплой на Beget

### Шаг 1: Подключение к хостингу

1. **Войдите в панель управления** Beget
2. **Перейдите в "Файловый менеджер"**
3. **Создайте папку** для проекта (например: `taxi_bot`)

### Шаг 2: Загрузка файлов

Загрузите следующие файлы в папку проекта:

```
taxi_bot/
├── webapp/
│   ├── index.html
│   └── app.js
├── config/
│   └── settings.py
├── database/
│   └── models.py
├── handlers/
│   └── registration.py
├── utils/
│   └── helpers.py
├── webapp_server.py
├── main.py
├── .env
└── requirements.txt
```

### Шаг 3: Настройка Python окружения

1. **Подключитесь по SSH** к хостингу
2. **Создайте виртуальное окружение:**

```bash
cd ~/taxi_bot
python3 -m venv venv
source venv/bin/activate
```

3. **Установите зависимости:**

```bash
pip install -r requirements.txt
```

### Шаг 4: Настройка веб-сервера

В панели Beget:

1. **Перейдите в "Сайты"**
2. **Создайте новый сайт** или используйте существующий
3. **Настройте Python приложение:**
   - **Путь к приложению:** `/home/username/taxi_bot/webapp_server.py`
   - **Точка входа:** `app`
   - **Версия Python:** 3.8+

### Шаг 5: Настройка переменных окружения

Создайте файл `.env` с вашими настройками:

```bash
# .env
BOT_TOKEN=8427558662:AAFWYBgy5pbrK44nQDgASjnh1rk2oEeQexg
ADMIN_ID=394085741
DATABASE_URL=sqlite:///taxi_bot.db
DEBUG=False
PORT=5000
```

### Шаг 6: Обновление URL в боте

После получения домена от Beget (например: `yourdomain.beget.tech`), обновите URL в main.py:

```python
# main.py
web_app = WebAppInfo(url="https://yourdomain.beget.tech")
```

### Шаг 7: Запуск бота

1. **Запустите веб-сервер** через панель Beget
2. **Запустите Telegram бота** через SSH:

```bash
cd ~/taxi_bot
source venv/bin/activate
python main.py &
```

## 🔧 Альтернативная настройка с webhook

Для большей надежности используйте webhook:

### 1. Создайте webhook endpoint

```python
# webhook_handler.py
from flask import Flask, request
from telegram import Update
from main import TaxiBot
import json

app = Flask(__name__)
bot_instance = TaxiBot()

@app.route('/webhook', methods=['POST'])
def webhook():
    """Обработчик webhook от Telegram"""
    if request.method == 'POST':
        update = Update.de_json(request.get_json(), bot_instance.application.bot)
        bot_instance.application.process_update(update)
    return 'OK'

@app.route('/setwebhook')
def set_webhook():
    """Установка webhook"""
    webhook_url = "https://yourdomain.beget.tech/webhook"
    bot_instance.application.bot.set_webhook(webhook_url)
    return f'Webhook set to {webhook_url}'

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
```

### 2. Объедините с основным приложением

```python
# combined_app.py
from flask import Flask, request, send_from_directory
from telegram import Update
from main import TaxiBot
import os

app = Flask(__name__)
bot_instance = TaxiBot()

# Mini App routes
@app.route('/')
def index():
    return send_from_directory('webapp', 'index.html')

@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory('webapp', filename)

# Webhook route
@app.route('/webhook', methods=['POST'])
def webhook():
    if request.method == 'POST':
        update = Update.de_json(request.get_json(), bot_instance.application.bot)
        bot_instance.application.process_update(update)
    return 'OK'

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port)
```

## 🐛 Устранение проблем

### Проблема: Приложение не запускается
**Решение:**
- Проверьте логи в панели Beget
- Убедитесь что все зависимости установлены
- Проверьте права доступа к файлам

### Проблема: Бот не отвечает
**Решение:**
- Проверьте что webhook установлен правильно
- Убедитесь что HTTPS работает
- Проверьте логи бота

### Проблема: Mini App не загружается
**Решение:**
- Проверьте что статические файлы доступны
- Убедитесь что URL обновлен в боте
- Проверьте HTTPS сертификат

## 📞 Поддержка

- **Документация Beget:** https://beget.com/ru/kb
- **Поддержка:** через тикет-систему в панели управления

---

✅ **После настройки ваш Mini App будет работать на домене Beget с HTTPS!**