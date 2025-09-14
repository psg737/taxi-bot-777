"""
Утилиты для работы с расчетами, геолокацией и прочими вспомогательными функциями
"""

import math
import random
import string
from datetime import datetime, timedelta
from typing import Tuple, Optional
import logging

logger = logging.getLogger(__name__)

class PriceCalculator:
    """Класс для расчета стоимости поездок"""
    
    def __init__(self, base_price: float, price_per_km: float, price_per_minute: float):
        self.base_price = base_price
        self.price_per_km = price_per_km
        self.price_per_minute = price_per_minute
    
    def calculate_distance(self, lat1: float, lon1: float, lat2: float, lon2: float) -> float:
        """
        Расчет расстояния между двумя точками по координатам (формула гаверсинуса)
        Возвращает расстояние в километрах
        """
        # Радиус Земли в километрах
        R = 6371.0
        
        # Преобразование градусов в радианы
        lat1_rad = math.radians(lat1)
        lon1_rad = math.radians(lon1)
        lat2_rad = math.radians(lat2)
        lon2_rad = math.radians(lon2)
        
        # Разности координат
        dlat = lat2_rad - lat1_rad
        dlon = lon2_rad - lon1_rad
        
        # Формула гаверсинуса
        a = math.sin(dlat/2)**2 + math.cos(lat1_rad) * math.cos(lat2_rad) * math.sin(dlon/2)**2
        c = 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))
        distance = R * c
        
        return round(distance, 2)
    
    def estimate_travel_time(self, distance_km: float, avg_speed_kmh: float = 40) -> int:
        """
        Оценка времени поездки в минутах
        """
        if distance_km <= 0:
            return 0
        
        time_hours = distance_km / avg_speed_kmh
        time_minutes = time_hours * 60
        
        # Добавляем время на светофоры и пробки (20% от времени)
        time_minutes *= 1.2
        
        return max(1, round(time_minutes))
    
    def calculate_price(self, distance_km: float, estimated_time_minutes: int, car_type_multiplier: float = 1.0) -> float:
        """
        Расчет стоимости поездки
        """
        if distance_km <= 0:
            return self.base_price * car_type_multiplier
        
        # Базовая стоимость + стоимость за километры + стоимость за время
        price = (
            self.base_price +
            (distance_km * self.price_per_km) +
            (estimated_time_minutes * self.price_per_minute)
        ) * car_type_multiplier
        
        return round(price, 2)

class AddressParser:
    """Класс для работы с адресами"""
    
    @staticmethod
    def parse_address(address_text: str) -> dict:
        """
        Парсинг адреса из текста
        В реальном проекте здесь была бы интеграция с API карт
        """
        # Простая заглушка для демонстрации
        return {
            'address': address_text.strip(),
            'lat': 55.7558 + random.uniform(-0.1, 0.1),  # Координаты Москвы с небольшим отклонением
            'lon': 37.6176 + random.uniform(-0.1, 0.1),
            'confidence': 0.9
        }
    
    @staticmethod
    def format_address(address: str) -> str:
        """Форматирование адреса для отображения"""
        return address.strip().title()

class TimeUtils:
    """Утилиты для работы со временем"""
    
    @staticmethod
    def format_datetime(dt: datetime) -> str:
        """Форматирование даты и времени для отображения"""
        return dt.strftime("%d.%m.%Y %H:%M")
    
    @staticmethod
    def format_duration(minutes: int) -> str:
        """Форматирование продолжительности"""
        if minutes < 60:
            return f"{minutes} мин"
        else:
            hours = minutes // 60
            remaining_minutes = minutes % 60
            if remaining_minutes == 0:
                return f"{hours} ч"
            else:
                return f"{hours} ч {remaining_minutes} мин"
    
    @staticmethod
    def get_moscow_time() -> datetime:
        """Получение текущего времени по Москве"""
        # В реальном проекте здесь была бы работа с часовыми поясами
        return datetime.now()

class ValidationUtils:
    """Утилиты для валидации данных"""
    
    @staticmethod
    def validate_phone(phone: str) -> bool:
        """Валидация номера телефона"""
        # Простая проверка российского номера
        phone_clean = ''.join(filter(str.isdigit, phone))
        return len(phone_clean) == 11 and phone_clean.startswith('7')
    
    @staticmethod
    def validate_car_number(car_number: str) -> bool:
        """Валидация номера автомобиля"""
        # Простая проверка российского номера
        car_number_clean = car_number.replace(' ', '').upper()
        return len(car_number_clean) >= 6 and len(car_number_clean) <= 9
    
    @staticmethod
    def generate_order_id() -> str:
        """Генерация уникального ID заказа"""
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        random_suffix = ''.join(random.choices(string.digits, k=4))
        return f"ORD{timestamp}{random_suffix}"

class TextFormatter:
    """Класс для форматирования текстовых сообщений"""
    
    @staticmethod
    def format_order_info(order: dict) -> str:
        """Форматирование информации о заказе"""
        car_type_emoji = {'economy': '🚗', 'business': '🚙', 'premium': '🚗'}
        status_emoji = {
            'pending': '⏳',
            'accepted': '✅',
            'in_progress': '🚗',
            'completed': '✔️',
            'cancelled': '❌'
        }
        
        text = f"""
{status_emoji.get(order['status'], '📋')} Заказ #{order['id']}

📍 Откуда: {order['from_address']}
📍 Куда: {order['to_address']}
{car_type_emoji.get(order['car_type'], '🚗')} Тип: {order['car_type'].title()}
💰 Стоимость: {order.get('estimated_price', 0)} ₽
⏰ Время заказа: {TimeUtils.format_datetime(datetime.fromisoformat(order['order_time']))}
📊 Статус: {order['status']}
"""
        
        if order.get('driver_name'):
            text += f"\n👤 Водитель: {order['driver_name']}"
        
        if order.get('car_model'):
            text += f"\n🚗 Автомобиль: {order['car_model']} {order.get('car_number', '')}"
        
        return text.strip()
    
    @staticmethod
    def format_driver_info(driver: dict) -> str:
        """Форматирование информации о водителе"""
        status = "🟢 Доступен" if driver.get('is_available') else "🔴 Занят"
        
        return f"""
👤 Водитель: {driver.get('first_name', '')} {driver.get('last_name', '')}
🚗 Автомобиль: {driver.get('car_model', '')} {driver.get('car_color', '')}
🔢 Номер: {driver.get('car_number', '')}
⭐ Рейтинг: {driver.get('rating', 5.0):.1f}/5.0
🚗 Поездок: {driver.get('total_trips', 0)}
{status}
"""

class NotificationManager:
    """Класс для управления уведомлениями"""
    
    @staticmethod
    def format_new_order_notification(order: dict) -> str:
        """Уведомление о новом заказе для водителей"""
        return f"""
🚨 НОВЫЙ ЗАКАЗ #{order['id']}

📍 Откуда: {order['from_address']}
📍 Куда: {order['to_address']}
💰 Стоимость: {order.get('estimated_price', 0)} ₽
⏱️ Примерное время: {order.get('estimated_time', 'не определено')} мин

Принять заказ?
"""
    
    @staticmethod
    def format_order_accepted_notification(order: dict, driver: dict) -> str:
        """Уведомление о принятии заказа для пассажира"""
        return f"""
✅ Ваш заказ принят!

👤 Водитель: {driver.get('first_name', '')}
🚗 Автомобиль: {driver.get('car_model', '')} {driver.get('car_color', '')}
🔢 Номер: {driver.get('car_number', '')}
⭐ Рейтинг: {driver.get('rating', 5.0):.1f}/5.0

Водитель уже едет к вам!
"""