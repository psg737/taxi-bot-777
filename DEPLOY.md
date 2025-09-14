# 🚀 Пошаговая инструкция по публикации Telegram бота такси

## 1. 🤖 Создание бота в Telegram

### Шаг 1: Создайте бота через BotFather
1. Откройте Telegram и найдите бота [@BotFather](https://t.me/botfather)
2. Отправьте команду `/newbot`
3. Введите название вашего бота (например: "Такси Экспресс")
4. Введите username бота (например: "taxi_express_bot")
5. Скопируйте полученный **токен** - он понадобится для настройки

### Шаг 2: Настройте описание и команды бота
```
/setdescription - Установите описание бота
/setcommands - Добавьте команды:

start - Регистрация в системе
menu - Главное меню
order - Заказать такси
profile - Мой профиль
balance - Мой баланс
help - Справка
```

### Шаг 3: Узнайте ваш Telegram ID
1. Напишите боту [@userinfobot](https://t.me/userinfobot)
2. Скопируйте ваш **User ID** - он нужен для админки

## 2. ⚙️ Настройка проекта

### Шаг 1: Установите зависимости
```bash
# Windows
install.bat

# Linux/macOS
chmod +x install.sh
./install.sh

# Или вручную:
pip install -r requirements.txt
```

### Шаг 2: Настройте конфигурацию
1. Скопируйте файл настроек:
```bash
copy .env.example .env
```

2. Отредактируйте файл `.env`:
```env
# Токен от BotFather
BOT_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz

# Ваш Telegram ID (для админки)
ADMIN_ID=123456789

# Настройки ценообразования
BASE_PRICE=100
PRICE_PER_KM=25
PRICE_PER_MINUTE=5

# Режим отладки
DEBUG=True
```

## 3. 🧪 Тестирование локально

### Запуск бота:
```bash
python main.py
```

### Проверка функций:
1. Напишите боту `/start` - должна начаться регистрация
2. Выберите роль (пассажир/водитель)
3. Заполните данные
4. Проверьте команды `/menu`, `/profile`, `/help`

### Тестирование базы данных:
```bash
python examples.py
```

## 4. 🌐 Публикация в интернете

### Вариант 1: VPS/Dedicated сервер

#### Подготовка сервера:
```bash
# Установка Python 3.8+
sudo apt update
sudo apt install python3 python3-pip python3-venv

# Создание пользователя для бота
sudo adduser taxibot
sudo su - taxibot

# Загрузка кода
git clone your-repository.git
cd taxi-bot
```

#### Установка зависимостей:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

#### Настройка автозапуска (systemd):
```bash
sudo nano /etc/systemd/system/taxibot.service
```

Содержимое файла:
```ini
[Unit]
Description=Telegram Taxi Bot
After=network.target

[Service]
Type=simple
User=taxibot
WorkingDirectory=/home/taxibot/taxi-bot
Environment=PATH=/home/taxibot/taxi-bot/venv/bin
ExecStart=/home/taxibot/taxi-bot/venv/bin/python main.py
Restart=always
RestartSec=3

[Install]
WantedBy=multi-user.target
```

Запуск службы:
```bash
sudo systemctl daemon-reload
sudo systemctl enable taxibot
sudo systemctl start taxibot
sudo systemctl status taxibot
```

### Вариант 2: Heroku (Бесплатно)

#### Подготовка проекта:
1. Создайте файл `Procfile`:
```
worker: python main.py
```

2. Создайте файл `runtime.txt`:
```
python-3.9.16
```

#### Деплой на Heroku:
```bash
# Установите Heroku CLI
# Создайте приложение
heroku create your-taxi-bot

# Установите переменные окружения
heroku config:set BOT_TOKEN=your_bot_token
heroku config:set ADMIN_ID=your_telegram_id
heroku config:set DEBUG=False

# Деплой
git add .
git commit -m "Initial commit"
git push heroku main

# Запуск worker
heroku ps:scale worker=1
```

### Вариант 3: Railway (Простой деплой)

1. Перейдите на [Railway.app](https://railway.app)
2. Подключите GitHub репозиторий
3. Добавьте переменные окружения в настройках
4. Railway автоматически задеплоит проект

### Вариант 4: Docker

#### Создайте Dockerfile:
```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "main.py"]
```

#### Запуск:
```bash
# Сборка образа
docker build -t taxi-bot .

# Запуск контейнера
docker run -d --name taxi-bot \
  -e BOT_TOKEN=your_token \
  -e ADMIN_ID=your_id \
  taxi-bot
```

## 5. 🔧 Настройка и мониторинг

### Логирование:
```bash
# Просмотр логов (systemd)
sudo journalctl -u taxibot -f

# Просмотр логов (Heroku)
heroku logs --tail

# Просмотр логов (Docker)
docker logs -f taxi-bot
```

### Резервное копирование базы данных:
```bash
# Создание бэкапа
cp taxi_bot.db backup_$(date +%Y%m%d_%H%M%S).db

# Автоматическое резервное копирование (cron)
0 2 * * * cp /path/to/taxi_bot.db /path/to/backups/backup_$(date +\%Y\%m\%d).db
```

### Мониторинг:
```bash
# Проверка статуса
systemctl status taxibot

# Перезапуск при необходимости
sudo systemctl restart taxibot
```

## 6. 🚀 Расширенная настройка

### Настройка webhook (для продакшена):
```python
# В main.py добавьте webhook вместо polling
app.run_webhook(
    listen="0.0.0.0",
    port=int(os.environ.get('PORT', 5000)),
    url_path=BOT_TOKEN,
    webhook_url="https://your-domain.com/" + BOT_TOKEN
)
```

### Настройка базы данных PostgreSQL:
```bash
# Установка PostgreSQL
pip install psycopg2-binary

# В settings.py измените DATABASE_URL
DATABASE_URL=postgresql://user:password@localhost/taxibot
```

### Интеграция с картами:
```python
# Добавьте в .env
YANDEX_MAPS_API_KEY=your_yandex_key
GOOGLE_MAPS_API_KEY=your_google_key
```

## 7. 🔒 Безопасность

### Основные меры:
1. **Никогда не публикуйте токены в коде**
2. **Используйте HTTPS для webhook**
3. **Ограничьте доступ к серверу**
4. **Регулярно обновляйте зависимости**

### Настройка файрвола:
```bash
sudo ufw allow ssh
sudo ufw allow 80
sudo ufw allow 443
sudo ufw enable
```

## 8. 📊 Аналитика и метрики

### Добавление счетчиков:
```python
# В database/models.py
def log_user_action(user_id, action):
    # Логирование действий пользователей
    pass

def get_statistics():
    # Получение статистики
    pass
```

## 9. 🆘 Решение проблем

### Частые ошибки:

1. **"Import telegram could not be resolved"**
   ```bash
   pip install python-telegram-bot==20.7
   ```

2. **"BOT_TOKEN не установлен"**
   - Проверьте файл `.env`
   - Убедитесь, что токен правильный

3. **"База данных заблокирована"**
   - Остановите все процессы бота
   - Перезапустите сервис

4. **Бот не отвечает**
   - Проверьте логи: `sudo journalctl -u taxibot`
   - Проверьте интернет-соединение сервера

### Полезные команды:
```bash
# Проверка процессов
ps aux | grep python

# Освобождение порта
sudo fuser -k 8000/tcp

# Проверка дискового пространства
df -h
```

## 10. ✅ Чек-лист перед запуском

- [ ] Бот создан через BotFather
- [ ] Токен добавлен в `.env`
- [ ] Admin ID настроен
- [ ] Зависимости установлены
- [ ] Бот протестирован локально
- [ ] Сервер настроен
- [ ] Автозапуск работает
- [ ] Логирование настроено
- [ ] Резервное копирование настроено
- [ ] Мониторинг работает

## 🎉 Поздравляем! 

Ваш Telegram бот такси готов к работе! 

Для поддержки и развития проекта не забудьте:
- ⭐ Поставить звезду репозиторию
- 🐛 Сообщать об ошибках
- 💡 Предлагать новые функции
- 📖 Улучшать документацию

**Удачного запуска! 🚖**