"""
Простой тест Telegram бота без зависимостей от других модулей
Используйте этот файл для быстрой проверки работы бота
"""

import logging
import asyncio

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Ваш токен бота
BOT_TOKEN = "8427558662:AAFWYBgy5pbrK44nQDgASjnh1rk2oEeQexg"
ADMIN_ID = 123456789  # Замените на ваш Telegram ID

def test_imports():
    """Проверка доступности библиотек"""
    try:
        from telegram import Update, BotCommand
        from telegram.ext import Application, CommandHandler, MessageHandler, filters
        print("✅ python-telegram-bot импортирован успешно")
        return True
    except ImportError as e:
        print(f"❌ Ошибка импорта: {e}")
        print("Установите зависимости: pip install python-telegram-bot")
        return False

async def start_command(update, context):
    """Команда /start"""
    user = update.effective_user
    welcome_text = f"""
🚖 Добро пожаловать в бот такси!

Привет, {user.first_name}!

Этот бот находится в стадии разработки.
Доступные команды:
/start - Это сообщение
/help - Справка
/test - Тест функций

Для полной функциональности используйте главный файл main.py
"""
    await update.message.reply_text(welcome_text)

async def help_command(update, context):
    """Команда /help"""
    help_text = """
🤖 Справка по боту такси

/start - Начать работу
/help - Эта справка  
/test - Тест базовых функций

Полная версия бота включает:
- Регистрацию пассажиров и водителей
- Систему заказов
- Управление балансом
- И многое другое!

Запустите main.py для полной функциональности.
"""
    await update.message.reply_text(help_text)

async def test_command(update, context):
    """Команда /test"""
    test_text = f"""
🧪 Тест базовых функций:

✅ Бот запущен и работает
✅ Токен: {BOT_TOKEN[:10]}...
✅ Команды обрабатываются
✅ Сообщения отправляются

👤 Ваша информация:
ID: {update.effective_user.id}
Имя: {update.effective_user.first_name}
Username: @{update.effective_user.username or 'не указан'}

Для полного тестирования запустите main.py
"""
    await update.message.reply_text(test_text)

async def echo_handler(update, context):
    """Обработчик всех текстовых сообщений"""
    text = update.message.text.lower()
    
    if "привет" in text or "hello" in text:
        await update.message.reply_text("Привет! Используйте /start для начала работы.")
    elif "такси" in text:
        await update.message.reply_text("🚖 Для заказа такси используйте полную версию бота (main.py)")
    elif "помощь" in text:
        await help_command(update, context)
    else:
        await update.message.reply_text(
            f"Получено сообщение: {update.message.text}\n"
            "Используйте /help для списка команд"
        )

def main():
    """Главная функция"""
    print("🚖 Запуск простого теста Telegram бота такси")
    print("=" * 50)
    
    # Проверка импортов
    if not test_imports():
        input("Нажмите Enter для выхода...")
        return
    
    # Импорт после проверки
    from telegram.ext import Application, CommandHandler, MessageHandler, filters
    
    try:
        # Создание приложения
        application = Application.builder().token(BOT_TOKEN).build()
        
        # Регистрация обработчиков
        application.add_handler(CommandHandler("start", start_command))
        application.add_handler(CommandHandler("help", help_command))
        application.add_handler(CommandHandler("test", test_command))
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo_handler))
        
        print("✅ Бот настроен успешно")
        print(f"🔑 Токен: {BOT_TOKEN[:10]}...")
        print("🚀 Запуск бота...")
        print("\nБот работает! Найдите его в Telegram и напишите /start")
        print("Для остановки нажмите Ctrl+C")
        
        # Запуск polling
        application.run_polling(allowed_updates=None)
        
    except Exception as e:
        print(f"❌ Ошибка запуска бота: {e}")
        input("Нажмите Enter для выхода...")

if __name__ == '__main__':
    main()