# 🚖 Taxi Bot Mini App

Telegram Mini App для заказа такси с интерактивной картой.

## 🌟 Особенности

### 📱 Интерактивная карта
- **OpenStreetMap** - бесплатная карта с подробной детализацией
- **Leaflet.js** - современная библиотека для работы с картами
- **Геолокация** - автоматическое определение местоположения пользователя

### 🎯 Функциональность
- ✅ Выбор точек на карте (клик по карте)
- ✅ Ввод адресов вручную (геокодирование)
- ✅ Построение маршрута с помощью OSRM
- ✅ Расчет стоимости поездки
- ✅ Выбор типа автомобиля (Эконом, Бизнес, Премиум)
- ✅ Отправка заказа в Telegram Bot

### 🗺️ Картографические сервисы
- **Карты**: OpenStreetMap (бесплатно)
- **Геокодирование**: Nominatim API (бесплатно)
- **Маршрутизация**: OSRM (бесплатно)

## 🚀 Запуск

### 1. Установка зависимостей
```bash
pip install -r requirements.txt
```

### 2. Запуск всех сервисов
```bash
python start_services.py
```

Или запуск по отдельности:

**Веб-сервер:**
```bash
python webapp_server.py
```

**Telegram Bot:**
```bash
python main.py
```

### 3. Доступ к Mini App
- **Локально**: http://localhost:5000
- **В Telegram**: через кнопку "🚖 Открыть карту заказа"

## 📂 Структура файлов

```
webapp/
├── index.html          # Главная страница Mini App
├── app.js             # JavaScript логика
└── README.md          # Документация

webapp_server.py       # Flask веб-сервер
start_services.py      # Скрипт запуска всех сервисов
```

## 🛠️ Технологии

### Frontend
- **HTML5** - структура приложения
- **CSS3** - стили и адаптивность
- **JavaScript ES6** - логика приложения
- **Telegram Web App API** - интеграция с Telegram

### Backend
- **Python 3.11** - основной язык
- **Flask 3.0** - веб-фреймворк
- **python-telegram-bot 20.7** - Telegram Bot API

### Карты и геосервисы
- **OpenStreetMap** - картографические данные
- **Leaflet 1.9.4** - JavaScript библиотека карт
- **Nominatim** - геокодирование (адрес ↔ координаты)
- **OSRM** - построение маршрутов

## 🎨 Пользовательский интерфейс

### Адаптивный дизайн
- 📱 Мобильная оптимизация
- 🎨 Telegram-стиль интерфейса
- 🌗 Поддержка темной/светлой темы

### Интерактивные элементы
- 🗺️ Полноэкранная карта
- 📍 Маркеры точек A и B
- 🚗 Выбор типа автомобиля
- 💰 Калькулятор стоимости
- ✈️ Отображение маршрута

## 🔧 Конфигурация

### Параметры карты
```javascript
// Центр карты (по умолчанию Москва)
const defaultCenter = [55.7558, 37.6176];
const defaultZoom = 10;
```

### Расценки
```javascript
const carTypes = {
    economy: { basePrice: 100, multiplier: 1.0 },
    business: { basePrice: 150, multiplier: 1.5 },
    premium: { basePrice: 200, multiplier: 2.0 }
};
```

## 🌐 API Endpoints

### Веб-сервер
- `GET /` - Главная страница Mini App
- `GET /<filename>` - Статические файлы
- `POST /api/order` - Создание заказа
- `GET /health` - Проверка состояния

### Внешние API
- **Nominatim**: `https://nominatim.openstreetmap.org/`
- **OSRM**: `https://router.project-osrm.org/`
- **OpenStreetMap**: `https://{s}.tile.openstreetmap.org/`

## 🔒 Безопасность

- ✅ Валидация данных от Telegram Web App
- ✅ HTTPS готовность
- ✅ Защита от XSS
- ✅ Ограничение CORS

## 📱 Использование

1. **Открыть бота** в Telegram
2. **Нажать /order** - открывается Mini App
3. **Выбрать точки** на карте или ввести адреса
4. **Построить маршрут** и выбрать тип авто
5. **Подтвердить заказ** - данные отправляются в бот

## 🚧 В разработке

- 🔄 Отслеживание заказа в реальном времени
- 🔄 Push-уведомления
- 🔄 История поездок в Mini App
- 🔄 Оплата через Telegram Payments

## 🌍 Деплой

### Heroku
```bash
# Подготовка
echo "web: python webapp_server.py" > Procfile

# Деплой
git add .
git commit -m "Deploy Mini App"
git push heroku main
```

### VPS
```bash
# Nginx конфигурация
server {
    listen 80;
    server_name yourdomain.com;
    
    location / {
        proxy_pass http://localhost:5000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

---

🎉 **Готово!** Теперь у вас есть современный Telegram Mini App для заказа такси с интерактивной картой!