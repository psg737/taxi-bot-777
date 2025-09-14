"""
Обработчики для регистрации пользователей
"""

from telegram import Update, ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove
from telegram.ext import ContextTypes, ConversationHandler
import logging

from database.models import db_manager
from config.settings import config
from utils.helpers import ValidationUtils

logger = logging.getLogger(__name__)

# Состояния для регистрации
CHOOSING_ROLE, ENTERING_NAME, ENTERING_PHONE, ENTERING_CAR_INFO = range(4)

class RegistrationHandler:
    """Класс для обработки регистрации пользователей"""
    
    @staticmethod
    async def start_registration(update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Начало процесса регистрации"""
        user = update.effective_user
        
        # Проверяем, есть ли пользователь в базе
        existing_user = db_manager.get_user(user.id)
        if existing_user:
            await update.message.reply_text(
                f"Вы уже зарегистрированы как {config.USER_ROLES[existing_user['role']]}!\n"
                "Используйте /menu для доступа к функциям бота."
            )
            return ConversationHandler.END
        
        # Предлагаем выбрать роль
        keyboard = [
            [KeyboardButton("👤 Пассажир"), KeyboardButton("🚗 Водитель")]
        ]
        reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)
        
        await update.message.reply_text(
            "Добро пожаловать в бот заказа такси! 🚖\n\n"
            "Для начала работы выберите вашу роль:",
            reply_markup=reply_markup
        )
        
        return CHOOSING_ROLE
    
    @staticmethod
    async def choose_role(update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Выбор роли пользователя"""
        text = update.message.text
        
        if "Пассажир" in text:
            context.user_data['role'] = 'passenger'
            role_text = "пассажира"
        elif "Водитель" in text:
            context.user_data['role'] = 'driver'
            role_text = "водителя"
        else:
            await update.message.reply_text("Пожалуйста, выберите роль из предложенных вариантов.")
            return CHOOSING_ROLE
        
        await update.message.reply_text(
            f"Отлично! Вы выбрали роль {role_text}.\n\n"
            "Теперь введите ваше полное имя:",
            reply_markup=ReplyKeyboardRemove()
        )
        
        return ENTERING_NAME
    
    @staticmethod
    async def enter_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Ввод имени пользователя"""
        name = update.message.text.strip()
        
        if len(name) < 2:
            await update.message.reply_text("Имя должно содержать минимум 2 символа. Попробуйте еще раз:")
            return ENTERING_NAME
        
        context.user_data['name'] = name
        
        # Запрашиваем номер телефона
        keyboard = [[KeyboardButton("📱 Поделиться номером телефона", request_contact=True)]]
        reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)
        
        await update.message.reply_text(
            f"Приятно познакомиться, {name}!\n\n"
            "Теперь поделитесь номером телефона для связи:",
            reply_markup=reply_markup
        )
        
        return ENTERING_PHONE
    
    @staticmethod
    async def enter_phone(update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка номера телефона"""
        user = update.effective_user
        
        # Пытаемся получить номер из контакта или текста
        if update.message.contact:
            phone = update.message.contact.phone_number
        else:
            phone = update.message.text.strip()
        
        # Валидация номера телефона
        if not ValidationUtils.validate_phone(phone):
            await update.message.reply_text(
                "Неверный формат номера телефона. Введите российский номер в формате +7XXXXXXXXXX или поделитесь контактом:"
            )
            return ENTERING_PHONE
        
        context.user_data['phone'] = phone
        
        # Если это водитель, запрашиваем информацию об автомобиле
        if context.user_data['role'] == 'driver':
            await update.message.reply_text(
                "Теперь введите информацию об автомобиле в формате:\n"
                "Марка Модель, Цвет, Номер\n\n"
                "Например: Toyota Camry, Белый, А123БВ777",
                reply_markup=ReplyKeyboardRemove()
            )
            return ENTERING_CAR_INFO
        else:
            # Завершаем регистрацию для пассажира
            return await RegistrationHandler.complete_registration(update, context)
    
    @staticmethod
    async def enter_car_info(update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Ввод информации об автомобиле для водителей"""
        car_info = update.message.text.strip()
        
        try:
            # Парсим информацию об автомобиле
            parts = [part.strip() for part in car_info.split(',')]
            
            if len(parts) < 3:
                await update.message.reply_text(
                    "Введите информацию в правильном формате:\n"
                    "Марка Модель, Цвет, Номер\n\n"
                    "Например: Toyota Camry, Белый, А123БВ777"
                )
                return ENTERING_CAR_INFO
            
            car_model = parts[0]
            car_color = parts[1]
            car_number = parts[2]
            
            # Валидация номера автомобиля
            if not ValidationUtils.validate_car_number(car_number):
                await update.message.reply_text(
                    "Неверный формат номера автомобиля. Попробуйте еще раз:"
                )
                return ENTERING_CAR_INFO
            
            context.user_data['car_model'] = car_model
            context.user_data['car_color'] = car_color
            context.user_data['car_number'] = car_number
            
            # Выбор типа автомобиля
            keyboard = [
                [KeyboardButton("🚗 Эконом"), KeyboardButton("🚙 Бизнес"), KeyboardButton("🚗 Премиум")]
            ]
            reply_markup = ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True)
            
            await update.message.reply_text(
                "Отлично! Теперь выберите класс вашего автомобиля:",
                reply_markup=reply_markup
            )
            
            return ENTERING_CAR_INFO
            
        except Exception as e:
            logger.error(f"Ошибка обработки информации об автомобиле: {e}")
            await update.message.reply_text(
                "Произошла ошибка. Введите информацию об автомобиле еще раз:"
            )
            return ENTERING_CAR_INFO
    
    @staticmethod
    async def complete_registration(update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Завершение регистрации"""
        user = update.effective_user
        user_data = context.user_data
        
        try:
            # Обработка выбора класса автомобиля для водителей
            if user_data['role'] == 'driver' and 'car_type' not in user_data:
                text = update.message.text
                if "Эконом" in text:
                    user_data['car_type'] = 'economy'
                elif "Бизнес" in text:
                    user_data['car_type'] = 'business'
                elif "Премиум" in text:
                    user_data['car_type'] = 'premium'
                else:
                    await update.message.reply_text("Пожалуйста, выберите класс автомобиля из предложенных вариантов.")
                    return ENTERING_CAR_INFO
            
            # Создаем пользователя в базе данных
            success = db_manager.create_user(
                telegram_id=user.id,
                username=user.username,
                first_name=user_data['name'],
                phone_number=user_data['phone'],
                role=user_data['role']
            )
            
            if not success:
                await update.message.reply_text(
                    "Произошла ошибка при регистрации. Попробуйте позже.",
                    reply_markup=ReplyKeyboardRemove()
                )
                return ConversationHandler.END
            
            # Если это водитель, создаем профиль водителя
            if user_data['role'] == 'driver':
                # Получаем ID пользователя
                created_user = db_manager.get_user(user.id)
                if created_user:
                    db_manager.create_driver_profile(
                        user_id=created_user['id'],
                        car_model=user_data['car_model'],
                        car_number=user_data['car_number'],
                        car_color=user_data['car_color'],
                        car_type=user_data['car_type']
                    )
            
            # Успешная регистрация
            role_name = config.USER_ROLES[user_data['role']]
            success_message = f"✅ Регистрация завершена!\n\nВы зарегистрированы как {role_name}."
            
            if user_data['role'] == 'driver':
                success_message += f"\n🚗 Автомобиль: {user_data['car_model']} {user_data['car_color']}"
                success_message += f"\n🔢 Номер: {user_data['car_number']}"
                success_message += f"\n📊 Класс: {config.CAR_TYPES[user_data['car_type']]['name']}"
            
            success_message += "\n\nИспользуйте /menu для доступа к функциям бота."
            
            await update.message.reply_text(
                success_message,
                reply_markup=ReplyKeyboardRemove()
            )
            
            # Очищаем данные пользователя
            context.user_data.clear()
            
            return ConversationHandler.END
            
        except Exception as e:
            logger.error(f"Ошибка завершения регистрации: {e}")
            await update.message.reply_text(
                "Произошла ошибка при завершении регистрации. Попробуйте позже.",
                reply_markup=ReplyKeyboardRemove()
            )
            return ConversationHandler.END
    
    @staticmethod
    async def cancel_registration(update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Отмена регистрации"""
        context.user_data.clear()
        await update.message.reply_text(
            "Регистрация отменена. Используйте /start для повторной регистрации.",
            reply_markup=ReplyKeyboardRemove()
        )
        return ConversationHandler.END

# Создаем ConversationHandler для регистрации
def get_registration_handler():
    """Возвращает ConversationHandler для регистрации"""
    from telegram.ext import CommandHandler, MessageHandler, filters
    
    return ConversationHandler(
        entry_points=[CommandHandler('start', RegistrationHandler.start_registration)],
        states={
            CHOOSING_ROLE: [MessageHandler(filters.TEXT & ~filters.COMMAND, RegistrationHandler.choose_role)],
            ENTERING_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, RegistrationHandler.enter_name)],
            ENTERING_PHONE: [
                MessageHandler(filters.CONTACT, RegistrationHandler.enter_phone),
                MessageHandler(filters.TEXT & ~filters.COMMAND, RegistrationHandler.enter_phone)
            ],
            ENTERING_CAR_INFO: [MessageHandler(filters.TEXT & ~filters.COMMAND, RegistrationHandler.enter_car_info)]
        },
        fallbacks=[CommandHandler('cancel', RegistrationHandler.cancel_registration)],
        name="registration",
        persistent=False
    )