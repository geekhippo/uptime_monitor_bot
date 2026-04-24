import logging
import sqlite3
import httpx
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, CommandHandler, Application
import asyncio
from apscheduler.schedulers.asyncio import AsyncIOScheduler
import os
from dotenv import load_dotenv

load_dotenv()
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")

# Настройка БД
def init_db():
    conn = sqlite3.connect("sites.db")
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS sites (url TEXT PRIMARY KEY, last_status TEXT)")
    conn.commit()
    conn.close()

init_db()

logging.basicConfig(level=logging.INFO)

async def add_site(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = context.args[0]
    conn = sqlite3.connect("sites.db")
    c = conn.cursor()
    try:
        c.execute("INSERT INTO sites (url, last_status) VALUES (?, ?)", (url, "UP"))
        conn.commit()
        await update.message.reply_text(f"Сайт {url} добавлен в мониторинг.")
    except sqlite3.IntegrityError:
        await update.message.reply_text("Сайт уже в списке.")
    finally:
        conn.close()

async def monitor_sites(context: ContextTypes.DEFAULT_TYPE):
    application = context.job.data
    conn = sqlite3.connect("sites.db")
    c = conn.cursor()
    c.execute("SELECT url, last_status FROM sites")
    sites = c.fetchall()
    
    async with httpx.AsyncClient() as client:
        for url, last_status in sites:
            try:
                response = await client.get(url, timeout=10)
                status = "UP" if response.status_code == 200 else "DOWN"
            except:
                status = "DOWN"
            
            if status != last_status:
                c.execute("UPDATE sites SET last_status = ? WHERE url = ?", (status, url))
                conn.commit()
                # Уведомляем владельца (нужно знать его chat_id)
                # Для простоты шлем всем, кто добавил сайт, но лучше хранить ID пользователя
                if status == "DOWN":
                    await application.bot.send_message(chat_id=context.job.context, text=f"⚠️ Сайт {url} недоступен!")
                else:
                    await application.bot.send_message(chat_id=context.job.context, text=f"✅ Сайт {url} снова работает!")
    conn.close()

async def get_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    conn = sqlite3.connect("sites.db")
    c = conn.cursor()
    c.execute("SELECT url, last_status FROM sites")
    sites = c.fetchall()
    conn.close()

    if not sites:
        await update.message.reply_text("Список сайтов пуст.")
        return

    report = "📊 Статус мониторинга:\n"
    for url, status in sites:
        icon = "✅" if status == "UP" else "⚠️"
        report += f"{icon} {url}: {status}\n"
    
    await update.message.reply_text(report)

if __name__ == '__main__':
    # ...
    application = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
    application.add_handler(CommandHandler("add", add_site))
    application.add_handler(CommandHandler("status", get_status))
    # ...

