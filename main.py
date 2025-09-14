"""
Основной файл Telegram бота такси
"""

import logging
import asyncio
from telegram import Update, BotCommand
from telegram.ext import Application, CommandHandler, MessageHandler, filters
from telegram.constants import ParseMode

# Импорты модулей проекта
from config.settings import config
from database.models import db_manager
from handlers.registration import get_registration_handler
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, WebAppInfo
import json

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class TaxiBot:
    """Основной класс Telegram бота такси"""
    
    def __init__(self):
        self.application = None
        self.setup_application()
    
    def setup_application(self):
        """Настройка приложения бота"""
        # Валидация конфигурации
        config.validate_config()
        
        # Создание приложения
        self.application = Application.builder().token(config.BOT_TOKEN).build()
        
        # Регистрация обработчиков
        self.register_handlers()
        
        logger.info("Бот настроен и готов к работе")
    
    def register_handlers(self):
        """Регистрация обработчиков команд и сообщений"""
        
        # Обработчик регистрации (ConversationHandler)
        registration_handler = get_registration_handler()
        self.application.add_handler(registration_handler)
        
        # Основные команды
        self.application.add_handler(CommandHandler("help", self.help_command))
        self.application.add_handler(CommandHandler("menu", self.menu_command))
        self.application.add_handler(CommandHandler("profile", self.profile_command))
        self.application.add_handler(CommandHandler("balance", self.balance_command))
        
        # Команды для пассажиров
        self.application.add_handler(CommandHandler("order", self.order_taxi_command))
        self.application.add_handler(CommandHandler("my_orders", self.my_orders_command))
        
        # Команды для водителей
        self.application.add_handler(CommandHandler("go_online", self.go_online_command))
        self.application.add_handler(CommandHandler("go_offline", self.go_offline_command))
        self.application.add_handler(CommandHandler("my_trips", self.my_trips_command))
        
        # Команды для администратора
        self.application.add_handler(CommandHandler("admin", self.admin_command))
        
        # Обработчик текстовых сообщений
        self.application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_text))
        
        # Обработчик локации
        self.application.add_handler(MessageHandler(filters.LOCATION, self.handle_location))
        
        # Обработчик данных от Web App
        self.application.add_handler(MessageHandler(filters.StatusUpdate.WEB_APP_DATA, self.handle_web_app_data))
        
        logger.info("Обработчики зарегистрированы")
    
    async def help_command(self, update: Update, context) -> None:
        """Команда помощи"""
        help_text = """
🤖 *Бот заказа такси*

*Основные команды:*
/start - Регистрация в системе
/menu - Главное меню
/profile - Мой профиль
/balance - Мой баланс
/help - Эта справка

*Для пассажиров:*
/order - Заказать такси
/my_orders - Мои заказы

*Для водителей:*
/go_online - Выйти на линию
/go_offline - Выйти с линии
/my_trips - Мои поездки

По вопросам обращайтесь к администратору: @admin
"""
        await update.message.reply_text(help_text, parse_mode=ParseMode.MARKDOWN)
    
    async def menu_command(self, update: Update, context) -> None:
        """Главное меню"""
        user = db_manager.get_user(update.effective_user.id)
        
        if not user:
            await update.message.reply_text(
                "Вы не зарегистрированы! Используйте /start для регистрации."
            )
            return
        
        role = user['role']
        name = user['first_name']
        balance = user['balance']
        
        if role == 'passenger':
            menu_text = f"""👋 Добро пожаловать, {name}!

💰 Ваш баланс: {balance} ₽

Доступные действия:
🚖 /order - Заказать такси
📋 /my_orders - Мои заказы
👤 /profile - Мой профиль
💳 /balance - Пополнить баланс
❓ /help - Справка"""
        else:  # driver
            driver = db_manager.get_driver_profile(user['id'])
            status = "🟢 На линии" if driver and driver['is_available'] else "🔴 Не на линии"
            
            menu_text = f"""👋 Добро пожаловать, {name}!

💰 Ваш баланс: {balance} ₽
📊 Статус: {status}

Доступные действия:
🟢 /go_online - Выйти на линию
🔴 /go_offline - Выйти с линии
🚗 /my_trips - Мои поездки
👤 /profile - Мой профиль
💳 /balance - Мой баланс
❓ /help - Справка"""
        
        await update.message.reply_text(menu_text)
    
    async def profile_command(self, update: Update, context) -> None:
        """Просмотр профиля"""
        user = db_manager.get_user(update.effective_user.id)
        
        if not user:
            await update.message.reply_text(
                "Вы не зарегистрированы! Используйте /start для регистрации."
            )
            return
        
        profile_text = f"""
👤 *Мой профиль*

Имя: {user['first_name']} {user.get('last_name', '')}
Телефон: {user.get('phone_number', 'Не указан')}
Роль: {config.USER_ROLES[user['role']]}
Баланс: {user['balance']} ₽
Дата регистрации: {user['registration_date']}
"""
        
        if user['role'] == 'driver':
            driver = db_manager.get_driver_profile(user['id'])
            if driver:
                profile_text += f"""
🚗 *Информация об автомобиле*

Модель: {driver['car_model']}
Цвет: {driver['car_color']}
Номер: {driver['car_number']}
Класс: {config.CAR_TYPES[driver['car_type']]['name']}
Рейтинг: {driver['rating']:.1f}/5.0
Поездок: {driver['total_trips']}
"""
        
        await update.message.reply_text(profile_text, parse_mode=ParseMode.MARKDOWN)
    
    async def balance_command(self, update: Update, context) -> None:
        """Информация о балансе"""
        user = db_manager.get_user(update.effective_user.id)
        
        if not user:
            await update.message.reply_text(
                "Вы не зарегистрированы! Используйте /start для регистрации."
            )
            return
        
        balance_text = f"""
💰 *Ваш баланс: {user['balance']} ₽*

Для пополнения баланса обратитесь к администратору или используйте платежные системы (функция в разработке).

История операций доступна в разделе профиля.
"""
        
        await update.message.reply_text(balance_text, parse_mode=ParseMode.MARKDOWN)
    
    async def order_taxi_command(self, update: Update, context) -> None:
        """Заказ такси через Mini App"""
        user = db_manager.get_user(update.effective_user.id)
        
        if not user:
            await update.message.reply_text(
                "Вы не зарегистрированы! Используйте /start для регистрации."
            )
            return
        
        if user['role'] != 'passenger':
            await update.message.reply_text("Эта функция доступна только пассажирам!")
            return
        
        # Создаем кнопку для открытия Mini App
        web_app = WebAppInfo(url="https://psg737.github.io/taxi-bot-777")
        keyboard = InlineKeyboardMarkup([
            [InlineKeyboardButton("🚖 Открыть карту заказа", web_app=web_app)]
        ])
        
        await update.message.reply_text(
            "🚖 *Заказ такси*\n\n"
            "🗺️ Откройте карту для выбора маршрута:\n\n"
            "• Выберите точку отправления\n"
            "• Укажите место назначения\n"
            "• Выберите тип автомобиля\n"
            "• Подтвердите заказ",
            reply_markup=keyboard,
            parse_mode=ParseMode.MARKDOWN
        )
    
    async def my_orders_command(self, update: Update, context) -> None:
        """Мои заказы"""
        user = db_manager.get_user(update.effective_user.id)
        
        if not user:
            await update.message.reply_text(
                "Вы не зарегистрированы! Используйте /start для регистрации."
            )
            return
        
        orders = db_manager.get_user_orders(user['id'], limit=5)
        
        if not orders:
            await update.message.reply_text("У вас пока нет заказов.")
            return
        
        orders_text = "📋 *Ваши последние заказы:*\n\n"
        
        for order in orders:
            status_emoji = {'pending': '⏳', 'accepted': '✅', 'in_progress': '🚗', 
                          'completed': '✔️', 'cancelled': '❌'}
            
            orders_text += f"""
{status_emoji.get(order['status'], '📋')} Заказ #{order['id']}
Откуда: {order['from_address']}
Куда: {order['to_address']}
Статус: {config.ORDER_STATUSES[order['status']]}
Стоимость: {order.get('estimated_price', 0)} ₽

"""
        
        await update.message.reply_text(orders_text, parse_mode=ParseMode.MARKDOWN)
    
    async def go_online_command(self, update: Update, context) -> None:
        """Выход водителя на линию"""
        user = db_manager.get_user(update.effective_user.id)
        
        if not user or user['role'] != 'driver':
            await update.message.reply_text("Эта функция доступна только водителям!")
            return
        
        success = db_manager.set_driver_availability(user['id'], True)
        
        if success:
            await update.message.reply_text("🟢 Вы вышли на линию! Ожидайте заказы.")
        else:
            await update.message.reply_text("Произошла ошибка. Попробуйте позже.")
    
    async def go_offline_command(self, update: Update, context) -> None:
        """Выход водителя с линии"""
        user = db_manager.get_user(update.effective_user.id)
        
        if not user or user['role'] != 'driver':
            await update.message.reply_text("Эта функция доступна только водителям!")
            return
        
        success = db_manager.set_driver_availability(user['id'], False)
        
        if success:
            await update.message.reply_text("🔴 Вы вышли с линии.")
        else:
            await update.message.reply_text("Произошла ошибка. Попробуйте позже.")
    
    async def my_trips_command(self, update: Update, context) -> None:
        """Поездки водителя"""
        await self.my_orders_command(update, context)
    
    async def admin_command(self, update: Update, context) -> None:
        """Админ-панель"""
        user_id = update.effective_user.id
        
        if user_id != config.ADMIN_ID:
            await update.message.reply_text("У вас нет прав администратора!")
            return
        
        admin_text = """
🔧 *Панель администратора*

Доступные команды:
- Статистика системы
- Управление пользователями
- Настройки тарифов

Функции будут реализованы в следующем обновлении.
"""
        
        await update.message.reply_text(admin_text, parse_mode=ParseMode.MARKDOWN)
    
    async def handle_text(self, update: Update, context) -> None:
        """Обработка текстовых сообщений"""
        text = update.message.text
        
        # Простая обработка команд через текст
        if "меню" in text.lower() or "menu" in text.lower():
            await self.menu_command(update, context)
        elif "помощь" in text.lower() or "help" in text.lower():
            await self.help_command(update, context)
        elif "профиль" in text.lower():
            await self.profile_command(update, context)
        elif "баланс" in text.lower():
            await self.balance_command(update, context)
        else:
            await update.message.reply_text(
                "Я не понимаю эту команду. Используйте /help для справки."
            )
    
    async def handle_location(self, update: Update, context) -> None:
        """Обработка локации"""
        location = update.message.location
        latitude = location.latitude
        longitude = location.longitude
        
        await update.message.reply_text(
            f"📍 Получена ваша локация: {latitude}, {longitude}\n"
            "Функция использования геолокации доступна в Mini App."
        )
    
    async def handle_web_app_data(self, update: Update, context) -> None:
        """Обработка данных от Web App"""
        try:
            # Получаем данные от Mini App
            web_app_data = update.effective_message.web_app_data.data
            order_data = json.loads(web_app_data)
            
            user = db_manager.get_user(update.effective_user.id)
            
            if not user:
                await update.effective_message.reply_text("Ошибка: пользователь не найден")
                return
            
            # Создаем заказ в базе данных
            order_id = db_manager.create_order(
                user_id=user['id'],
                from_address=order_data.get('from_address', ''),
                to_address=order_data.get('to_address', ''),
                car_type=order_data.get('car_type', 'economy'),
                estimated_price=order_data.get('estimated_price', '0₽').replace('₽', ''),
                from_latitude=order_data.get('from_coords', {}).get('lat') if order_data.get('from_coords') else None,
                from_longitude=order_data.get('from_coords', {}).get('lng') if order_data.get('from_coords') else None,
                to_latitude=order_data.get('to_coords', {}).get('lat') if order_data.get('to_coords') else None,
                to_longitude=order_data.get('to_coords', {}).get('lng') if order_data.get('to_coords') else None
            )
            
            if order_id:
                # Успешно создали заказ
                car_type_name = config.CAR_TYPES.get(order_data.get('car_type', 'economy'), {}).get('name', 'Эконом')
                
                success_message = f"""✅ *Заказ создан успешно!*

🏷️ Номер заказа: #{order_id}

📍 *Маршрут:*
🔵 От: {order_data.get('from_address', '...')}
🔴 До: {order_data.get('to_address', '...')}

🚗 Тип авто: {car_type_name}
💰 Стоимость: {order_data.get('estimated_price', '0₽')}
⏱️ Время подачи: 3-7 мин

🔍 Ищем водителя..."""
                
                await update.effective_message.reply_text(
                    success_message,
                    parse_mode=ParseMode.MARKDOWN
                )
                
                # Отправляем уведомление водителям (пока заглушка)
                logger.info(f"Новый заказ #{order_id} создан")
            else:
                await update.effective_message.reply_text(
                    "❌ Ошибка при создании заказа. Попробуйте позже."
                )
                
        except Exception as e:
            logger.error(f"Ошибка обработки данных Web App: {e}")
            await update.effective_message.reply_text(
                "❌ Ошибка обработки заказа. Попробуйте еще раз."
            )
    
    async def set_bot_commands(self):
        """Установка меню команд бота"""
        commands = [
            BotCommand(command="start", description="Регистрация в системе"),
            BotCommand(command="menu", description="Главное меню"),
            BotCommand(command="profile", description="Мой профиль"),
            BotCommand(command="balance", description="Мой баланс"),
            BotCommand(command="order", description="Заказать такси"),
            BotCommand(command="my_orders", description="Мои заказы"),
            BotCommand(command="help", description="Справка"),
        ]
        
        await self.application.bot.set_my_commands(commands)
        logger.info("Команды бота установлены")
    
    async def error_handler(self, update: Update, context) -> None:
        """Обработчик ошибок"""
        logger.error(f"Exception while handling an update: {context.error}")
        
        if update and update.effective_message:
            await update.effective_message.reply_text(
                "Произошла ошибка при обработке вашего запроса. Попробуйте позже."
            )
    
    def run(self):
        """Запуск бота"""
        # Добавляем обработчик ошибок
        self.application.add_error_handler(self.error_handler)
        
        # Запускаем бота
        logger.info("Запуск бота...")
        
        # Устанавливаем команды при запуске
        async def post_init(application):
            await self.set_bot_commands()
        
        self.application.post_init = post_init
        
        # Запуск polling
        self.application.run_polling(allowed_updates=Update.ALL_TYPES)

def main():
    """Главная функция"""
    try:
        # Инициализация базы данных
        logger.info("Инициализация базы данных...")
        db_manager.init_database()
        
        # Создание и запуск бота
        bot = TaxiBot()
        bot.run()
        
    except Exception as e:
        logger.error(f"Критическая ошибка: {e}")
        raise

if __name__ == '__main__':
    main()