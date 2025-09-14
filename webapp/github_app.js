// Telegram Web App для GitHub Pages (статичная версия)
let tg = window.Telegram.WebApp;
tg.expand();
tg.ready();

// Переменные для карты и маркеров
let map;
let fromMarker = null;
let toMarker = null;
let routeControl = null;
let isSelectingFrom = false;
let isSelectingTo = false;
let selectedCarType = 'business';

// Расценки
const carTypes = {
    economy: { name: 'Эконом', multiplier: 1.0, basePrice: 100 },
    business: { name: 'Бизнес', multiplier: 1.5, basePrice: 150 },
    premium: { name: 'Премиум', multiplier: 2.0, basePrice: 200 }
};

// Инициализация карты
function initMap() {
    // Создаем карту с центром в Москве
    map = L.map('map').setView([55.7558, 37.6176], 10);
    
    // Добавляем слой OpenStreetMap
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap contributors',
        maxZoom: 19
    }).addTo(map);
    
    // Обработчик клика по карте
    map.on('click', onMapClick);
    
    // Пытаемся получить текущее местоположение
    if (navigator.geolocation) {
        navigator.geolocation.getCurrentPosition(
            (position) => {
                const lat = position.coords.latitude;
                const lng = position.coords.longitude;
                map.setView([lat, lng], 13);
                showStatus('Ваше местоположение определено', 'success');
            },
            (error) => {
                console.log('Geolocation error:', error);
                showStatus('Не удалось определить местоположение', 'error');
            }
        );
    }
}

// Обработчик клика по карте
function onMapClick(e) {
    if (isSelectingFrom) {
        setFromLocation(e.latlng);
        isSelectingFrom = false;
        showStatus('Точка отправления установлена', 'success');
    } else if (isSelectingTo) {
        setToLocation(e.latlng);
        isSelectingTo = false;
        showStatus('Точка назначения установлена', 'success');
    }
}

// Установка точки отправления
function setFromLocation(latlng) {
    if (fromMarker) {
        map.removeLayer(fromMarker);
    }
    
    fromMarker = L.marker([latlng.lat, latlng.lng], {
        icon: L.divIcon({
            className: 'custom-div-icon',
            html: '<div style="background-color: #4CAF50; color: white; border-radius: 50%; width: 30px; height: 30px; display: flex; align-items: center; justify-content: center; font-weight: bold;">A</div>',
            iconSize: [30, 30],
            iconAnchor: [15, 15]
        })
    }).addTo(map);
    
    // Получаем адрес по координатам
    reverseGeocode(latlng.lat, latlng.lng, 'fromAddress');
}

// Установка точки назначения
function setToLocation(latlng) {
    if (toMarker) {
        map.removeLayer(toMarker);
    }
    
    toMarker = L.marker([latlng.lat, latlng.lng], {
        icon: L.divIcon({
            className: 'custom-div-icon',
            html: '<div style="background-color: #f44336; color: white; border-radius: 50%; width: 30px; height: 30px; display: flex; align-items: center; justify-content: center; font-weight: bold;">B</div>',
            iconSize: [30, 30],
            iconAnchor: [15, 15]
        })
    }).addTo(map);
    
    // Получаем адрес по координатам
    reverseGeocode(latlng.lat, latlng.lng, 'toAddress');
}

// Обратное геокодирование (координаты -> адрес)
async function reverseGeocode(lat, lng, inputId) {
    try {
        const response = await fetch(`https://nominatim.openstreetmap.org/reverse?format=json&lat=${lat}&lon=${lng}&addressdetails=1`);
        const data = await response.json();
        
        if (data && data.display_name) {
            document.getElementById(inputId).value = data.display_name;
        }
    } catch (error) {
        console.error('Reverse geocoding error:', error);
    }
}

// Прямое геокодирование (адрес -> координаты)
async function geocode(address) {
    try {
        const response = await fetch(`https://nominatim.openstreetmap.org/search?format=json&q=${encodeURIComponent(address)}&limit=1`);
        const data = await response.json();
        
        if (data && data.length > 0) {
            return {
                lat: parseFloat(data[0].lat),
                lng: parseFloat(data[0].lon)
            };
        }
        return null;
    } catch (error) {
        console.error('Geocoding error:', error);
        return null;
    }
}

// Выбор точки отправления на карте
function selectFromLocation() {
    isSelectingFrom = true;
    isSelectingTo = false;
    showStatus('Нажмите на карту для выбора точки отправления', 'success');
}

// Выбор точки назначения на карте
function selectToLocation() {
    isSelectingFrom = false;
    isSelectingTo = true;
    showStatus('Нажмите на карту для выбора точки назначения', 'success');
}

// Выбор типа автомобиля
function selectCarType(type) {
    selectedCarType = type;
    
    // Обновляем UI
    document.querySelectorAll('.car-type').forEach(el => {
        el.classList.remove('selected');
    });
    document.querySelector(`[data-type="${type}"]`).classList.add('selected');
    
    // Пересчитываем стоимость если маршрут уже построен
    if (document.getElementById('routeInfo').classList.contains('active')) {
        updatePrice();
    }
}

// Расчет маршрута
async function calculateRoute() {
    const fromInput = document.getElementById('fromAddress');
    const toInput = document.getElementById('toAddress');
    
    let fromCoords = null;
    let toCoords = null;
    
    // Получаем координаты точек
    if (fromMarker) {
        fromCoords = fromMarker.getLatLng();
    } else if (fromInput.value) {
        fromCoords = await geocode(fromInput.value);
        if (fromCoords) {
            setFromLocation(fromCoords);
        }
    }
    
    if (toMarker) {
        toCoords = toMarker.getLatLng();
    } else if (toInput.value) {
        toCoords = await geocode(toInput.value);
        if (toCoords) {
            setToLocation(toCoords);
        }
    }
    
    if (!fromCoords || !toCoords) {
        showStatus('Пожалуйста, укажите точки отправления и назначения', 'error');
        return;
    }
    
    // Удаляем предыдущий маршрут
    if (routeControl) {
        map.removeControl(routeControl);
    }
    
    try {
        // Создаем маршрут с помощью OSRM
        const routeUrl = `https://router.project-osrm.org/route/v1/driving/${fromCoords.lng},${fromCoords.lat};${toCoords.lng},${toCoords.lat}?overview=full&geometries=geojson`;
        const response = await fetch(routeUrl);
        const data = await response.json();
        
        if (data.routes && data.routes.length > 0) {
            const route = data.routes[0];
            const distance = (route.distance / 1000).toFixed(1); // км
            const duration = Math.round(route.duration / 60); // мин
            
            // Отображаем маршрут на карте
            const routeLine = L.geoJSON(route.geometry, {
                style: {
                    color: '#0088cc',
                    weight: 5,
                    opacity: 0.7
                }
            }).addTo(map);
            
            // Подгоняем карту под маршрут
            map.fitBounds(routeLine.getBounds(), { padding: [20, 20] });
            
            // Обновляем информацию о маршруте
            updateRouteInfo(distance, duration);
            
            showStatus('Маршрут построен успешно!', 'success');
        } else {
            showStatus('Не удалось построить маршрут', 'error');
        }
    } catch (error) {
        console.error('Route calculation error:', error);
        showStatus('Ошибка при расчете маршрута', 'error');
    }
}

// Обновление информации о маршруте
function updateRouteInfo(distance, duration) {
    document.getElementById('distance').textContent = `${distance} км`;
    document.getElementById('duration').textContent = `${duration} мин`;
    
    updatePrice(distance);
    
    document.getElementById('routeInfo').classList.add('active');
    document.getElementById('orderBtn').disabled = false;
}

// Расчет стоимости
function updatePrice(distance = null) {
    if (!distance) {
        const distanceText = document.getElementById('distance').textContent;
        distance = parseFloat(distanceText);
    }
    
    if (distance && !isNaN(distance)) {
        const carConfig = carTypes[selectedCarType];
        const price = Math.round(carConfig.basePrice + (distance * 25 * carConfig.multiplier));
        document.getElementById('price').textContent = `${price} ₽`;
    }
}

// Заказ такси (статичная версия для GitHub Pages)
async function orderTaxi() {
    const fromAddress = document.getElementById('fromAddress').value;
    const toAddress = document.getElementById('toAddress').value;
    const distance = document.getElementById('distance').textContent;
    const duration = document.getElementById('duration').textContent;
    const price = document.getElementById('price').textContent;
    
    if (!fromAddress || !toAddress) {
        showStatus('Пожалуйста, укажите адреса', 'error');
        return;
    }
    
    // Создаем объект заказа
    const orderData = {
        from_address: fromAddress,
        to_address: toAddress,
        car_type: selectedCarType,
        distance: distance,
        duration: duration,
        estimated_price: price,
        from_coords: fromMarker ? fromMarker.getLatLng() : null,
        to_coords: toMarker ? toMarker.getLatLng() : null
    };
    
    try {
        // Для GitHub Pages - отправляем данные напрямую в Telegram
        if (tg.initDataUnsafe && tg.initDataUnsafe.user) {
            tg.sendData(JSON.stringify(orderData));
            showStatus('Заказ отправлен! Ожидайте подтверждения...', 'success');
        } else {
            // Fallback - показываем информацию о заказе
            const orderInfo = `🚖 Заказ создан!

📍 Откуда: ${fromAddress}
🎯 Куда: ${toAddress}
🚗 Тип: ${carTypes[selectedCarType].name}
💰 Стоимость: ${price}`;
            showStatus('Заказ подготовлен! (демо режим)', 'success');
            
            // Показываем информацию в алерте
            setTimeout(() => {
                alert(orderInfo);
            }, 1000);
        }
    } catch (error) {
        console.error('Order error:', error);
        showStatus('Ошибка при создании заказа', 'error');
    }
}

// Показать статус
function showStatus(message, type) {
    const statusEl = document.getElementById('status');
    statusEl.textContent = message;
    statusEl.className = `status ${type}`;
    
    // Скрываем статус через 3 секунды
    setTimeout(() => {
        statusEl.className = 'status';
    }, 3000);
}

// Обработчики ввода адресов
document.addEventListener('DOMContentLoaded', function() {
    initMap();
    
    // Обработчик ввода адреса отправления
    document.getElementById('fromAddress').addEventListener('change', async function() {
        const address = this.value;
        if (address) {
            const coords = await geocode(address);
            if (coords) {
                setFromLocation(coords);
            }
        }
    });
    
    // Обработчик ввода адреса назначения
    document.getElementById('toAddress').addEventListener('change', async function() {
        const address = this.value;
        if (address) {
            const coords = await geocode(address);
            if (coords) {
                setToLocation(coords);
            }
        }
    });
});

// Telegram Web App события
if (typeof tg !== 'undefined') {
    tg.onEvent('mainButtonClicked', function() {
        orderTaxi();
    });
    
    // Настройка главной кнопки Telegram
    tg.MainButton.text = "🚖 Заказать такси";
    tg.MainButton.show();
}