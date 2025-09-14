"""
Тестовый файл для проверки команды menu без конфликтов
"""

import asyncio
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# Токен вашего бота
BOT_TOKEN = "8427558662:AAFWYBgy5pbrK44nQDgASjnh1rk2oEeQexg"

async def menu_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Тестовая команда меню"""
    user_id = update.effective_user.id
    name = update.effective_user.first_name or "Пользователь"
    
    menu_text = f"""👋 Добро пожаловать, {name}!

💰 Ваш баланс: 500 ₽

Доступные действия:
🚖 /order - Заказать такси
📋 /my_orders - Мои заказы
👤 /profile - Мой профиль
💳 /balance - Пополнить баланс
❓ /help - Справка"""
    
    await update.message.reply_text(menu_text)

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Команда старт"""
    await update.message.reply_text("Привет! Используйте /menu для просмотра меню.")

async def main():
    """Главная функция"""
    try:
        # Создаем приложение
        application = Application.builder().token(BOT_TOKEN).build()
        
        # Регистрируем обработчики
        application.add_handler(CommandHandler("start", start_command))
        application.add_handler(CommandHandler("menu", menu_command))
        
        print("Тестовый бот запущен...")
        
        # Запускаем бота
        application.run_polling()
        
    except Exception as e:
        print(f"Ошибка: {e}")

def run_bot():
    """Функция для запуска бота"""
    try:
        # Создаем приложение
        application = Application.builder().token(BOT_TOKEN).build()
        
        # Регистрируем обработчики
        application.add_handler(CommandHandler("start", start_command))
        application.add_handler(CommandHandler("menu", menu_command))
        
        print("Тестовый бот запущен...")
        
        # Запускаем бота
        application.run_polling()
        
    except Exception as e:
        print(f"Ошибка: {e}")

if __name__ == '__main__':
    run_bot()