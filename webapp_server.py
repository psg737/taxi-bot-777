"""
Веб-сервер для хостинга Telegram Mini App
"""

from flask import Flask, send_from_directory, request, jsonify
import os
import logging

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# Путь к файлам веб-приложения
WEBAPP_DIR = os.path.join(os.path.dirname(__file__), 'webapp')

@app.route('/')
def index():
    """Главная страница Mini App"""
    return send_from_directory(WEBAPP_DIR, 'index.html')

@app.route('/<path:filename>')
def serve_static(filename):
    """Статические файлы"""
    return send_from_directory(WEBAPP_DIR, filename)

@app.route('/api/order', methods=['POST'])
def create_order():
    """API для создания заказа"""
    try:
        data = request.get_json()
        logger.info(f"Получен заказ: {data}")
        
        # Здесь можно добавить дополнительную обработку заказа
        # Например, сохранение в базу данных
        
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

@app.route('/health')
def health_check():
    """Проверка здоровья сервера"""
    return jsonify({'status': 'ok'})

if __name__ == '__main__':
    # Запуск сервера
    port = int(os.environ.get('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)