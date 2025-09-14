# Скопируйте этот код в Google Colab для мгновенного запуска бота

# Установка зависимостей
!pip install python-telegram-bot==20.7 python-dotenv==1.0.0

# Создание файла .env
import os
os.environ['BOT_TOKEN'] = '8427558662:AAFWYBgy5pbrK44nQDgASjnh1rk2oEeQexg'
os.environ['ADMIN_ID'] = '394085741'
os.environ['DEBUG'] = 'True'

# Упрощенный бот для быстрого тестирования
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters
from telegram.constants import ParseMode

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.environ['BOT_TOKEN']
ADMIN_ID = int(os.environ['ADMIN_ID'])

async def start_command(update: Update, context):
    user = update.effective_user
    welcome_text = f"""
🚖 Добро пожаловать в бот такси!

Привет, {user.first_name}!

Доступные команды:
/start - Начать работу
/help - Справка
/admin - Админ-панель (для вас)
/test - Тест функций

Ваш бот работает в облаке! ☁️
"""
    await update.message.reply_text(welcome_text)

async def help_command(update: Update, context):
    help_text = """
🤖 Справка по боту такси

/start - Начать работу
/help - Эта справка
/admin - Админ-панель
/test - Тест функций

Бот успешно запущен в Google Colab!
"""
    await update.message.reply_text(help_text)

async def admin_command(update: Update, context):
    user_id = update.effective_user.id
    if user_id == ADMIN_ID:
        admin_text = f"""
🔧 Панель администратора

Привет, администратор!
Ваш ID: {user_id}
Токен: {BOT_TOKEN[:10]}...

Бот работает успешно! ✅
"""
    else:
        admin_text = "У вас нет прав администратора!"
    
    await update.message.reply_text(admin_text)

async def test_command(update: Update, context):
    test_text = f"""
🧪 Тест функций:

✅ Бот запущен в облаке
✅ Команды работают
✅ Сообщения отправляются

👤 Ваша информация:
ID: {update.effective_user.id}
Имя: {update.effective_user.first_name}
"""
    await update.message.reply_text(test_text)

async def echo_handler(update: Update, context):
    text = update.message.text.lower()
    if "такси" in text:
        await update.message.reply_text("🚖 Функция заказа такси в разработке!")
    elif "привет" in text:
        await update.message.reply_text("Привет! Используйте /start")
    else:
        await update.message.reply_text(f"Получено: {update.message.text}")

def main():
    print("🚀 Запуск Telegram бота такси в Google Colab...")
    
    application = Application.builder().token(BOT_TOKEN).build()
    
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("admin", admin_command))
    application.add_handler(CommandHandler("test", test_command))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo_handler))
    
    print("✅ Бот настроен!")
    print(f"🔑 Токен: {BOT_TOKEN[:10]}...")
    print("🚀 Запуск...")
    
    # Запуск polling
    application.run_polling(allowed_updates=None)

# Запуск бота
if __name__ == '__main__':
    main()