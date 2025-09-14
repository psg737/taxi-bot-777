"""
Модуль для работы с базой данных SQLite
Содержит модели для пользователей, водителей, заказов и истории поездок
"""

import sqlite3
import logging
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
import os

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class DatabaseManager:
    """Класс для управления базой данных SQLite"""
    
    def __init__(self, db_path: str = "taxi_bot.db"):
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self):
        """Создает подключение к базе данных"""
        return sqlite3.connect(self.db_path)
    
    def init_database(self):
        """Инициализация базы данных с созданием всех необходимых таблиц"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            # Таблица пользователей
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    telegram_id INTEGER UNIQUE NOT NULL,
                    username TEXT,
                    first_name TEXT,
                    last_name TEXT,
                    phone_number TEXT,
                    role TEXT NOT NULL CHECK (role IN ('passenger', 'driver')),
                    balance REAL DEFAULT 0.0,
                    registration_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    is_active BOOLEAN DEFAULT 1,
                    avatar_path TEXT
                )
            ''')
            
            # Таблица профилей водителей
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS drivers (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    car_model TEXT,
                    car_number TEXT,
                    car_color TEXT,
                    car_type TEXT DEFAULT 'economy' CHECK (car_type IN ('economy', 'business', 'premium')),
                    driver_license TEXT,
                    is_available BOOLEAN DEFAULT 0,
                    rating REAL DEFAULT 5.0,
                    total_trips INTEGER DEFAULT 0,
                    current_location_lat REAL,
                    current_location_lon REAL,
                    last_location_update TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id)
                )
            ''')
            
            # Таблица заказов
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS orders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    passenger_id INTEGER NOT NULL,
                    driver_id INTEGER,
                    from_address TEXT NOT NULL,
                    to_address TEXT NOT NULL,
                    from_lat REAL,
                    from_lon REAL,
                    to_lat REAL,
                    to_lon REAL,
                    car_type TEXT DEFAULT 'economy' CHECK (car_type IN ('economy', 'business', 'premium')),
                    status TEXT DEFAULT 'pending' CHECK (status IN ('pending', 'accepted', 'in_progress', 'completed', 'cancelled')),
                    estimated_price REAL,
                    final_price REAL,
                    estimated_time INTEGER,
                    order_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    start_time TIMESTAMP,
                    end_time TIMESTAMP,
                    cancellation_reason TEXT,
                    passenger_rating INTEGER CHECK (passenger_rating BETWEEN 1 AND 5),
                    driver_rating INTEGER CHECK (driver_rating BETWEEN 1 AND 5),
                    FOREIGN KEY (passenger_id) REFERENCES users (id),
                    FOREIGN KEY (driver_id) REFERENCES users (id)
                )
            ''')
            
            # Таблица платежей
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS payments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    order_id INTEGER,
                    amount REAL NOT NULL,
                    payment_type TEXT NOT NULL CHECK (payment_type IN ('top_up', 'payment', 'refund')),
                    payment_method TEXT DEFAULT 'balance',
                    status TEXT DEFAULT 'pending' CHECK (status IN ('pending', 'completed', 'failed', 'cancelled')),
                    transaction_id TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    processed_at TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (id),
                    FOREIGN KEY (order_id) REFERENCES orders (id)
                )
            ''')
            
            # Таблица настроек системы
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS system_settings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    setting_name TEXT UNIQUE NOT NULL,
                    setting_value TEXT NOT NULL,
                    description TEXT,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Добавляем базовые настройки
            cursor.execute('''
                INSERT OR IGNORE INTO system_settings (setting_name, setting_value, description)
                VALUES 
                ('base_price', '100', 'Базовая стоимость поездки'),
                ('price_per_km', '25', 'Стоимость за километр'),
                ('price_per_minute', '5', 'Стоимость за минуту ожидания'),
                ('max_search_radius', '10', 'Максимальный радиус поиска водителей в км')
            ''')
            
            conn.commit()
            logger.info("База данных инициализирована успешно")

    # Методы для работы с пользователями
    def create_user(self, telegram_id: int, username: str, first_name: str, 
                   last_name: str = None, phone_number: str = None, role: str = 'passenger') -> bool:
        """Создание нового пользователя"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO users (telegram_id, username, first_name, last_name, phone_number, role)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (telegram_id, username, first_name, last_name, phone_number, role))
                conn.commit()
                logger.info(f"Пользователь создан: {telegram_id}, роль: {role}")
                return True
        except sqlite3.IntegrityError:
            logger.warning(f"Пользователь с telegram_id {telegram_id} уже существует")
            return False
        except Exception as e:
            logger.error(f"Ошибка создания пользователя: {e}")
            return False

    def get_user(self, telegram_id: int) -> Optional[Dict[str, Any]]:
        """Получение пользователя по telegram_id"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT * FROM users WHERE telegram_id = ?
                ''', (telegram_id,))
                row = cursor.fetchone()
                if row:
                    columns = [description[0] for description in cursor.description]
                    return dict(zip(columns, row))
                return None
        except Exception as e:
            logger.error(f"Ошибка получения пользователя: {e}")
            return None

    def update_user_balance(self, telegram_id: int, amount: float) -> bool:
        """Обновление баланса пользователя"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE users SET balance = balance + ? WHERE telegram_id = ?
                ''', (amount, telegram_id))
                conn.commit()
                return cursor.rowcount > 0
        except Exception as e:
            logger.error(f"Ошибка обновления баланса: {e}")
            return False

    # Методы для работы с водителями
    def create_driver_profile(self, user_id: int, car_model: str, car_number: str, 
                            car_color: str, car_type: str = 'economy') -> bool:
        """Создание профиля водителя"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO drivers (user_id, car_model, car_number, car_color, car_type)
                    VALUES (?, ?, ?, ?, ?)
                ''', (user_id, car_model, car_number, car_color, car_type))
                conn.commit()
                return True
        except Exception as e:
            logger.error(f"Ошибка создания профиля водителя: {e}")
            return False

    def get_driver_profile(self, user_id: int) -> Optional[Dict[str, Any]]:
        """Получение профиля водителя"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT d.*, u.first_name, u.last_name FROM drivers d
                    JOIN users u ON d.user_id = u.id
                    WHERE d.user_id = ?
                ''', (user_id,))
                row = cursor.fetchone()
                if row:
                    columns = [description[0] for description in cursor.description]
                    return dict(zip(columns, row))
                return None
        except Exception as e:
            logger.error(f"Ошибка получения профиля водителя: {e}")
            return None

    def set_driver_availability(self, user_id: int, is_available: bool) -> bool:
        """Установка доступности водителя"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE drivers SET is_available = ? WHERE user_id = ?
                ''', (is_available, user_id))
                conn.commit()
                return cursor.rowcount > 0
        except Exception as e:
            logger.error(f"Ошибка обновления доступности водителя: {e}")
            return False

    # Методы для работы с заказами
    def create_order(self, user_id: int, from_address: str, to_address: str,
                    car_type: str = 'economy', estimated_price: str = '0',
                    from_latitude: float = None, from_longitude: float = None,
                    to_latitude: float = None, to_longitude: float = None) -> Optional[int]:
        """Создание нового заказа"""
        try:
            # Преобразуем стоимость в число
            if isinstance(estimated_price, str):
                estimated_price = float(''.join(filter(str.isdigit, estimated_price)) or '0')
            
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO orders (passenger_id, from_address, to_address, car_type, estimated_price,
                                       from_latitude, from_longitude, to_latitude, to_longitude)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (user_id, from_address, to_address, car_type, estimated_price,
                      from_latitude, from_longitude, to_latitude, to_longitude))
                conn.commit()
                logger.info(f"Заказ создан: ID={cursor.lastrowid}, пользователь={user_id}")
                return cursor.lastrowid
        except Exception as e:
            logger.error(f"Ошибка создания заказа: {e}")
            return None

    def get_order(self, order_id: int) -> Optional[Dict[str, Any]]:
        """Получение заказа по ID"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT o.*, 
                           up.first_name as passenger_name, up.phone_number as passenger_phone,
                           ud.first_name as driver_name, ud.phone_number as driver_phone
                    FROM orders o
                    LEFT JOIN users up ON o.passenger_id = up.id
                    LEFT JOIN users ud ON o.driver_id = ud.id
                    WHERE o.id = ?
                ''', (order_id,))
                row = cursor.fetchone()
                if row:
                    columns = [description[0] for description in cursor.description]
                    return dict(zip(columns, row))
                return None
        except Exception as e:
            logger.error(f"Ошибка получения заказа: {e}")
            return None

    def update_order_status(self, order_id: int, status: str, driver_id: int = None) -> bool:
        """Обновление статуса заказа"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                if driver_id:
                    cursor.execute('''
                        UPDATE orders SET status = ?, driver_id = ? WHERE id = ?
                    ''', (status, driver_id, order_id))
                else:
                    cursor.execute('''
                        UPDATE orders SET status = ? WHERE id = ?
                    ''', (status, order_id))
                
                # Если заказ принят, устанавливаем время начала
                if status == 'accepted':
                    cursor.execute('''
                        UPDATE orders SET start_time = CURRENT_TIMESTAMP WHERE id = ?
                    ''', (order_id,))
                # Если заказ завершен, устанавливаем время окончания
                elif status == 'completed':
                    cursor.execute('''
                        UPDATE orders SET end_time = CURRENT_TIMESTAMP WHERE id = ?
                    ''', (order_id,))
                
                conn.commit()
                return cursor.rowcount > 0
        except Exception as e:
            logger.error(f"Ошибка обновления статуса заказа: {e}")
            return False

    def get_available_drivers(self, car_type: str = None) -> List[Dict[str, Any]]:
        """Получение списка доступных водителей"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                query = '''
                    SELECT d.*, u.first_name, u.last_name, u.phone_number 
                    FROM drivers d
                    JOIN users u ON d.user_id = u.id
                    WHERE d.is_available = 1 AND u.is_active = 1
                '''
                params = []
                
                if car_type:
                    query += ' AND d.car_type = ?'
                    params.append(car_type)
                
                cursor.execute(query, params)
                rows = cursor.fetchall()
                columns = [description[0] for description in cursor.description]
                return [dict(zip(columns, row)) for row in rows]
        except Exception as e:
            logger.error(f"Ошибка получения доступных водителей: {e}")
            return []

    def get_user_orders(self, user_id: int, limit: int = 10) -> List[Dict[str, Any]]:
        """Получение заказов пользователя"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT o.*, 
                           up.first_name as passenger_name,
                           ud.first_name as driver_name,
                           d.car_model, d.car_number, d.car_color
                    FROM orders o
                    LEFT JOIN users up ON o.passenger_id = up.id
                    LEFT JOIN users ud ON o.driver_id = ud.id
                    LEFT JOIN drivers d ON o.driver_id = d.user_id
                    WHERE o.passenger_id = ? OR o.driver_id = ?
                    ORDER BY o.order_time DESC
                    LIMIT ?
                ''', (user_id, user_id, limit))
                rows = cursor.fetchall()
                columns = [description[0] for description in cursor.description]
                return [dict(zip(columns, row)) for row in rows]
        except Exception as e:
            logger.error(f"Ошибка получения заказов пользователя: {e}")
            return []

    def get_system_setting(self, setting_name: str) -> Optional[str]:
        """Получение системной настройки"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT setting_value FROM system_settings WHERE setting_name = ?
                ''', (setting_name,))
                row = cursor.fetchone()
                return row[0] if row else None
        except Exception as e:
            logger.error(f"Ошибка получения настройки: {e}")
            return None

# Создаем экземпляр менеджера базы данных
db_manager = DatabaseManager()