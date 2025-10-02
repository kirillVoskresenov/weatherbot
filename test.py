import requests
import logging
from telegram import Bot
from apscheduler.schedulers.blocking import BlockingScheduler
import pytz
import asyncio

# === НАСТРОЙКИ ===
TELEGRAM_TOKEN = '8314026645:AAGpncUjBCG4i-mayjxG2UJ3zTov3NE03NE'
CHAT_ID = '622753203'
OPENWEATHER_API_KEY = '8222e2717b14d988b1adde50847f3f88'
CITY = 'Sankt-Peterburg'  # или 'London', 'Paris' и т.д.

logging.basicConfig(level=logging.INFO)

def get_weather():
    url = "http://api.openweathermap.org/data/2.5/weather"
    params = {
        'q': CITY,
        'appid': OPENWEATHER_API_KEY,
        'units': 'metric',
        'lang': 'ru'
    }
    try:
        response = requests.get(url, params=params)
        data = response.json()
        if response.status_code == 200:
            temp = round(data['main']['temp'])
            desc = data['weather'][0]['description'].capitalize()
            return f"🌤 Погода в {CITY}: {temp}°C, {desc}"
        else:
            return "Не удалось получить погоду."
    except Exception as e:
        logging.error(f"Ошибка: {e}")
        return "Ошибка при загрузке погоды."

def send_weather():
    logging.info("Начинаю отправку прогноза...")
    message = get_weather()
    logging.info(f"Сформированное сообщение: {message}")

    async def _send():
        bot = Bot(token=TELEGRAM_TOKEN)
        await bot.send_message(chat_id=CHAT_ID, text=message)

    try:
        asyncio.run(_send())
        logging.info("✅ Прогноз успешно отправлен!")
    except Exception as e:
        logging.error(f"❌ Ошибка при отправке: {e}")

if __name__ == '__main__':
    scheduler = BlockingScheduler(timezone=pytz.timezone('Europe/Moscow'))
    scheduler.add_job(send_weather, 'cron', hour=00, minute=2)
    logging.info("Бот запущен. Отправка в 8:00 по Москве.")
    try:
        scheduler.start()
    except KeyboardInterrupt:
        logging.info("Бот остановлен.")