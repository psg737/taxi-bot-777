"""
Модуль конфигурации для Telegram бота такси
"""

import os
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

class Config:
    """Класс конфигурации приложения"""
    
    # Основные настройки бота
    BOT_TOKEN = os.getenv('BOT_TOKEN')
    ADMIN_ID = int(os.getenv('ADMIN_ID', 0))
    DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
    
    # Настройки базы данных
    DATABASE_URL = os.getenv('DATABASE_URL', 'sqlite:///taxi_bot.db')
    
    # Настройки платежной системы
    PAYMENT_TOKEN = os.getenv('PAYMENT_TOKEN', '')
    
    # Настройки ценообразования
    BASE_PRICE = float(os.getenv('BASE_PRICE', 100))
    PRICE_PER_KM = float(os.getenv('PRICE_PER_KM', 25))
    PRICE_PER_MINUTE = float(os.getenv('PRICE_PER_MINUTE', 5))
    
    # Настройки геолокации
    MAPS_API_KEY = os.getenv('MAPS_API_KEY', '')
    
    # Максимальный радиус поиска водителей (в км)
    MAX_SEARCH_RADIUS = 10
    
    # Время ожидания ответа от водителя (в секундах)
    DRIVER_RESPONSE_TIMEOUT = 60
    
    # Типы автомобилей и их коэффициенты
    CAR_TYPES = {
        'economy': {'name': 'Эконом', 'multiplier': 1.0, 'emoji': '🚗'},
        'business': {'name': 'Бизнес', 'multiplier': 1.5, 'emoji': '🚙'},
        'premium': {'name': 'Премиум', 'multiplier': 2.0, 'emoji': '🚗'}
    }
    
    # Статусы заказов
    ORDER_STATUSES = {
        'pending': 'В ожидании водителя',
        'accepted': 'Принят водителем',
        'in_progress': 'В пути',
        'completed': 'Завершен',
        'cancelled': 'Отменен'
    }
    
    # Роли пользователей
    USER_ROLES = {
        'passenger': 'Пассажир',
        'driver': 'Водитель'
    }
    
    @classmethod
    def validate_config(cls):
        """Проверка обязательных настроек"""
        if not cls.BOT_TOKEN:
            raise ValueError("BOT_TOKEN не установлен в переменных окружения")
        
        if not cls.ADMIN_ID:
            raise ValueError("ADMIN_ID не установлен в переменных окружения")
        
        return True

# Создаем экземпляр конфигурации
config = Config()