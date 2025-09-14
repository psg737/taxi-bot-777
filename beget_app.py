"""
Объединенное приложение для деплоя на Beget.com
Включает веб-сервер для Mini App и webhook для Telegram бота
"""

from flask import Flask, request, send_from_directory, jsonify
from telegram import Update
import os
import logging
import asyncio
import json

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Импорт бота (только если нужен webhook)
bot_instance = None
try:
    from main import TaxiBot
    bot_instance = TaxiBot()
    logger.info("Telegram бот инициализирован")
except Exception as e:
    logger.error(f"Ошибка инициализации бота: {e}")

# Путь к файлам веб-приложения
WEBAPP_DIR = os.path.join(os.path.dirname(__file__), 'webapp')

# ================== MINI APP ROUTES ==================

@app.route('/')
def index():
    """Главная страница Mini App"""
    return send_from_directory(WEBAPP_DIR, 'index.html')

@app.route('/<path:filename>')
def serve_static(filename):
    """Статические файлы"""
    try:
        return send_from_directory(WEBAPP_DIR, filename)
    except Exception as e:
        logger.error(f"Ошибка загрузки файла {filename}: {e}")
        return "File not found", 404

@app.route('/api/order', methods=['POST'])
def create_order():
    """API для создания заказа"""
    try:
        data = request.get_json()
        logger.info(f"Получен заказ: {data}")
        
        return jsonify({
            'success': True,
            'message': 'Заказ принят',
            'order_id': 'ORDER_' + str(hash(str(data)))
        })
    except Exception as e:
        logger.error(f"Ошибка создания заказа: {e}")
        return jsonify({
            'success': False,
            'message': 'Ошибка сервера'
        }), 500

# ================== TELEGRAM WEBHOOK ==================

@app.route('/webhook', methods=['POST'])
def webhook():
    """Обработчик webhook от Telegram"""
    if not bot_instance:
        return jsonify({'error': 'Bot not initialized'}), 500
    
    try:
        if request.method == 'POST':
            update_data = request.get_json()
            logger.info(f"Получен update от Telegram: {update_data}")
            
            # Создаем Update объект
            update = Update.de_json(update_data, bot_instance.application.bot)
            
            # Обрабатываем update асинхронно
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(
                bot_instance.application.process_update(update)
            )
            loop.close()
            
        return 'OK'
    except Exception as e:
        logger.error(f"Ошибка обработки webhook: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/setwebhook')
def set_webhook():
    """Установка webhook URL"""
    if not bot_instance:
        return jsonify({'error': 'Bot not initialized'}), 500
    
    try:
        # Получаем домен из переменной окружения или заголовков
        domain = os.environ.get('WEBHOOK_DOMAIN') or request.host
        webhook_url = f"https://{domain}/webhook"
        
        # Устанавливаем webhook
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(
            bot_instance.application.bot.set_webhook(webhook_url)
        )
        loop.close()
        
        if result:
            logger.info(f"Webhook установлен: {webhook_url}")
            return jsonify({
                'success': True,
                'webhook_url': webhook_url,
                'message': 'Webhook установлен успешно'
            })
        else:
            return jsonify({
                'success': False,
                'message': 'Ошибка установки webhook'
            }), 500
            
    except Exception as e:
        logger.error(f"Ошибка установки webhook: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/deletewebhook')
def delete_webhook():
    """Удаление webhook"""
    if not bot_instance:
        return jsonify({'error': 'Bot not initialized'}), 500
    
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        result = loop.run_until_complete(
            bot_instance.application.bot.delete_webhook()
        )
        loop.close()
        
        return jsonify({
            'success': True,
            'message': 'Webhook удален'
        })
    except Exception as e:
        logger.error(f"Ошибка удаления webhook: {e}")
        return jsonify({'error': str(e)}), 500

# ================== СЛУЖЕБНЫЕ ROUTES ==================

@app.route('/health')
def health_check():
    """Проверка здоровья сервера"""
    return jsonify({
        'status': 'ok',
        'bot_status': 'initialized' if bot_instance else 'not_initialized',
        'webapp_status': 'active'
    })

@app.route('/info')
def app_info():
    """Информация о приложении"""
    return jsonify({
        'app': 'Telegram Taxi Bot Mini App',
        'version': '1.0.0',
        'endpoints': {
            'miniapp': '/',
            'webhook': '/webhook',
            'set_webhook': '/setwebhook',
            'health': '/health'
        }
    })

# ================== ERROR HANDLERS ==================

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

# ================== MAIN ==================

if __name__ == '__main__':
    # Конфигурация для разных окружений
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('DEBUG', 'False').lower() == 'true'
    host = os.environ.get('HOST', '0.0.0.0')
    
    logger.info(f"Запуск приложения на {host}:{port}")
    logger.info(f"Debug режим: {debug}")
    logger.info(f"Бот инициализирован: {bot_instance is not None}")
    
    # Запуск Flask приложения
    app.run(
        host=host,
        port=port,
        debug=debug,
        threaded=True  # Важно для webhook
    )