# 🌐 Настройка ngrok для Mini App

## Установка ngrok

1. **Скачайте ngrok**: https://ngrok.com/download
2. **Распакуйте** в любую папку
3. **Зарегистрируйтесь** на ngrok.com (бесплатно)
4. **Получите токен** в личном кабинете

## Настройка

```bash
# Установите токен (замените YOUR_TOKEN на ваш токен)
ngrok config add-authtoken YOUR_TOKEN
```

## Запуск

```bash
# В новом терминале запустите ngrok
ngrok http 5000
```

Вы получите URL вида: `https://abc123.ngrok.io`

## Обновление бота

Замените в main.py:
```python
web_app = WebAppInfo(url="https://abc123.ngrok.io")  # Вместо localhost:5000
```

## Альтернатива через PowerShell

```powershell
# Скачать ngrok
Invoke-WebRequest -Uri "https://bin.equinox.io/c/bNyj1mQVY4c/ngrok-v3-stable-windows-amd64.zip" -OutFile "ngrok.zip"
Expand-Archive ngrok.zip -DestinationPath .
./ngrok http 5000
```