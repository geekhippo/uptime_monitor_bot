#!/bin/bash

echo "🚀 Запуск установки @uptime_monitor_bot..."

# 1. Проверка Docker
if ! command -v docker &> /dev/null; then
    echo "📦 Docker не найден. Устанавливаю..."
    curl -fsSL https://get.docker.com -o get-docker.sh
    sh get-docker.sh
fi

# 2. Создание директории
mkdir -p uptime_monitor_bot
cd uptime_monitor_bot

# 3. Запрос данных
echo "📝 Нам понадобятся ваши ключи API."
read -p "Введите TELEGRAM_TOKEN: " TELEGRAM_TOKEN < /dev/tty
read -p "Введите ADMIN_CHAT_ID: " ADMIN_CHAT_ID < /dev/tty

cat <<EOF > .env
TELEGRAM_TOKEN=$TELEGRAM_TOKEN
ADMIN_CHAT_ID=$ADMIN_CHAT_ID
EOF

# 4. Скачивание файлов
echo "📥 Скачиваю файлы бота..."
curl -sSL https://raw.githubusercontent.com/geekhippo/uptime_monitor_bot/master/bot.py -o bot.py
curl -sSL https://raw.githubusercontent.com/geekhippo/uptime_monitor_bot/master/Dockerfile -o Dockerfile
curl -sSL https://raw.githubusercontent.com/geekhippo/uptime_monitor_bot/master/requirements.txt -o requirements.txt

# 5. Сборка и запуск
echo "🏗️ Собираю и запускаю бота..."
docker build -t uptime-bot .
docker stop uptime-bot 2>/dev/null || true
docker rm uptime-bot 2>/dev/null || true
docker run --name uptime-bot --env-file .env -d --restart unless-stopped uptime-bot

echo "🎉 Готово! Бот @uptime_monitor_bot запущен."
echo "Логи: docker logs -f uptime-bot"
