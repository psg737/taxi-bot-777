"""
Примеры использования API Telegram бота такси
Этот файл содержит примеры взаимодействия с базой данных
"""

from database.models import db_manager
from utils.helpers import PriceCalculator, AddressParser, TextFormatter
from config.settings import config

def example_create_users():
    """Пример создания пользователей"""
    print("=== Создание тестовых пользователей ===")
    
    # Создание пассажира
    passenger_created = db_manager.create_user(
        telegram_id=123456789,
        username="passenger_test",
        first_name="Иван",
        last_name="Иванов",
        phone_number="+79161234567",
        role="passenger"
    )
    print(f"Пассажир создан: {passenger_created}")
    
    # Создание водителя
    driver_created = db_manager.create_user(
        telegram_id=987654321,
        username="driver_test",
        first_name="Петр",
        last_name="Петров",
        phone_number="+79169876543",
        role="driver"
    )
    print(f"Водитель создан: {driver_created}")
    
    # Создание профиля водителя
    if driver_created:
        driver_user = db_manager.get_user(987654321)
        profile_created = db_manager.create_driver_profile(
            user_id=driver_user['id'],
            car_model="Toyota Camry",
            car_number="А123БВ777",
            car_color="Белый",
            car_type="business"
        )
        print(f"Профиль водителя создан: {profile_created}")

def example_calculate_price():
    """Пример расчета стоимости поездки"""
    print("\n=== Расчет стоимости поездки ===")
    
    calculator = PriceCalculator(
        base_price=config.BASE_PRICE,
        price_per_km=config.PRICE_PER_KM,
        price_per_minute=config.PRICE_PER_MINUTE
    )
    
    # Координаты (пример: от Красной площади до Шереметьево)
    lat1, lon1 = 55.7539, 37.6208  # Красная площадь
    lat2, lon2 = 55.9736, 37.4125  # Шереметьево
    
    distance = calculator.calculate_distance(lat1, lon1, lat2, lon2)
    travel_time = calculator.estimate_travel_time(distance)
    
    print(f"Расстояние: {distance} км")
    print(f"Время в пути: {travel_time} мин")
    
    # Расчет для разных типов авто
    for car_type, info in config.CAR_TYPES.items():
        price = calculator.calculate_price(distance, travel_time, info['multiplier'])
        print(f"{info['name']}: {price} ₽")

def example_create_order():
    """Пример создания заказа"""
    print("\n=== Создание заказа ===")
    
    # Получаем пассажира
    passenger = db_manager.get_user(123456789)
    if not passenger:
        print("Пассажир не найден!")
        return
    
    # Создаем заказ
    order_id = db_manager.create_order(
        passenger_id=passenger['id'],
        from_address="Красная площадь, 1",
        to_address="Аэропорт Шереметьево",
        car_type="economy",
        estimated_price=850.0
    )
    
    print(f"Заказ создан с ID: {order_id}")
    
    if order_id:
        # Получаем информацию о заказе
        order = db_manager.get_order(order_id)
        formatted_order = TextFormatter.format_order_info(order)
        print("Информация о заказе:")
        print(formatted_order)

def example_driver_operations():
    """Пример операций водителя"""
    print("\n=== Операции водителя ===")
    
    # Получаем водителя
    driver = db_manager.get_user(987654321)
    if not driver:
        print("Водитель не найден!")
        return
    
    # Водитель выходит на линию
    online_result = db_manager.set_driver_availability(driver['id'], True)
    print(f"Водитель вышел на линию: {online_result}")
    
    # Получаем доступных водителей
    available_drivers = db_manager.get_available_drivers('business')
    print(f"Доступных водителей бизнес-класса: {len(available_drivers)}")
    
    # Показываем информацию о водителе
    if available_drivers:
        driver_info = TextFormatter.format_driver_info(available_drivers[0])
        print("Информация о водителе:")
        print(driver_info)

def example_order_workflow():
    """Пример полного цикла заказа"""
    print("\n=== Полный цикл заказа ===")
    
    # 1. Пассажир создает заказ
    passenger = db_manager.get_user(123456789)
    driver = db_manager.get_user(987654321)
    
    if not passenger or not driver:
        print("Пользователи не найдены!")
        return
    
    order_id = db_manager.create_order(
        passenger_id=passenger['id'],
        from_address="ул. Тверская, 15",
        to_address="ул. Арбат, 25",
        car_type="economy",
        estimated_price=320.0
    )
    
    print(f"1. Заказ создан: #{order_id}")
    
    # 2. Водитель принимает заказ
    accept_result = db_manager.update_order_status(order_id, 'accepted', driver['id'])
    print(f"2. Заказ принят водителем: {accept_result}")
    
    # 3. Поездка началась
    progress_result = db_manager.update_order_status(order_id, 'in_progress')
    print(f"3. Поездка началась: {progress_result}")
    
    # 4. Поездка завершена
    complete_result = db_manager.update_order_status(order_id, 'completed')
    print(f"4. Поездка завершена: {complete_result}")
    
    # Получаем финальную информацию о заказе
    final_order = db_manager.get_order(order_id)
    formatted_order = TextFormatter.format_order_info(final_order)
    print("\nФинальная информация о заказе:")
    print(formatted_order)

def example_user_history():
    """Пример получения истории пользователя"""
    print("\n=== История пользователя ===")
    
    passenger = db_manager.get_user(123456789)
    if not passenger:
        print("Пассажир не найден!")
        return
    
    orders = db_manager.get_user_orders(passenger['id'], limit=5)
    print(f"Найдено заказов: {len(orders)}")
    
    for order in orders:
        print(f"Заказ #{order['id']}: {order['from_address']} → {order['to_address']} ({order['status']})")

def run_examples():
    """Запуск всех примеров"""
    print("🚖 Демонстрация API Telegram бота такси")
    print("=" * 50)
    
    try:
        # Инициализация базы данных
        db_manager.init_database()
        
        # Запуск примеров
        example_create_users()
        example_calculate_price()
        example_create_order()
        example_driver_operations()
        example_order_workflow()
        example_user_history()
        
        print("\n✅ Все примеры выполнены успешно!")
        
    except Exception as e:
        print(f"\n❌ Ошибка при выполнении примеров: {e}")

if __name__ == "__main__":
    run_examples()