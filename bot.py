import telebot
from telebot import types
from dotenv import load_dotenv
import os
import io
from analytics import calculate_business_metrics, generate_revenue_by_month_chart, execute_sql_query, generate_simple_report

load_dotenv()


TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")

if not TELEGRAM_BOT_TOKEN or TELEGRAM_BOT_TOKEN == "YOUR_BOT_TOKEN":
    print("Ошибка: Токен Telegram бота не установлен в .env")
    exit()

bot = telebot.TeleBot(TELEGRAM_BOT_TOKEN)

def get_main_keyboard():
    """Возвращает основную клавиатуру с командами."""
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=False)
    btn1 = types.KeyboardButton("📊 Метрики")
    btn2 = types.KeyboardButton("📈 График Выручки")
    btn3 = types.KeyboardButton("📄 Отчет")
    btn4 = types.KeyboardButton("💻 SQL Запрос")
    markup.row(btn1, btn2)
    markup.row(btn3, btn4)
    return markup


@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    """Отправляет приветственное сообщение и основную клавиатуру."""
    welcome_text = (
        "Привет! Я — Аналитический Бот для E-commerce.\n"
        "Я могу предоставить тебе ключевые бизнес-метрики, графики, отчеты и выполнить произвольный SQL-запрос.\n"
        "Выбери нужную опцию на клавиатуре ниже."
    )
    bot.send_message(message.chat.id, welcome_text, reply_markup=get_main_keyboard())

@bot.message_handler(func=lambda message: message.text == "📊 Метрики")
def handle_metrics(message):
    """Обрабатывает запрос на ключевые метрики."""
    bot.send_chat_action(message.chat.id, 'typing')
    metrics = calculate_business_metrics()
    bot.send_message(message.chat.id, metrics)

@bot.message_handler(func=lambda message: message.text == "📈 График Выручки")
def handle_chart(message):
    """Обрабатывает запрос на график выручки по месяцам."""
    bot.send_chat_action(message.chat.id, 'upload_photo')
    chart_bytes = generate_revenue_by_month_chart()
    
    if chart_bytes:
        photo = io.BytesIO(chart_bytes)
        photo.name = 'revenue_chart.png'
        bot.send_photo(message.chat.id, photo, caption="График: Выручка по Месяцам")
    else:
        bot.send_message(message.chat.id, "Ошибка при генерации графика. Проверьте подключение к БД и данные.")

@bot.message_handler(func=lambda message: message.text == "📄 Отчет")
def handle_report(message):
    """Обрабатывает запрос на генерацию отчета (отправляет как файл .md)."""
    bot.send_chat_action(message.chat.id, 'upload_document')
    report_bytes = generate_simple_report()
    
    if report_bytes:
        doc = io.BytesIO(report_bytes)
        doc.name = 'analytics_report.md'
        bot.send_document(message.chat.id, doc, caption="Сгенерированный аналитический отчет.")
    else:
        bot.send_message(message.chat.id, "Ошибка при генерации отчета.")

@bot.message_handler(func=lambda message: message.text == "💻 SQL Запрос")
def handle_sql_prompt(message):
    """Запрашивает у пользователя SQL-запрос."""
    msg = bot.send_message(message.chat.id, "Отправьте мне SQL-запрос (только SELECT). Например:\n`SELECT * FROM ecommerce_orders LIMIT 5;`", 
                           reply_markup=types.ForceReply(selective=False))
    bot.register_next_step_handler(msg, handle_sql_query)

def handle_sql_query(message):
    """Обрабатывает полученный SQL-запрос."""
    sql_query = message.text
    bot.send_chat_action(message.chat.id, 'typing')
    
    result = execute_sql_query(sql_query)
    # Отправка результата без parse_mode для избежания ошибок Markdown
    # или используем parse_mode='HTML' если нужно форматирование
    try:
        bot.send_message(message.chat.id, result)
    except Exception as e:
        # Если сообщение слишком длинное, разбиваем на части
        if "message is too long" in str(e):
            parts = [result[i:i+4000] for i in range(0, len(result), 4000)]
            for part in parts:
                bot.send_message(message.chat.id, part)
        else:
            bot.send_message(message.chat.id, f"Ошибка при отправке результата: {e}")


#Запуск
if __name__ == '__main__':
    print("Бот запущен. Ожидание сообщений...")
    try:
        bot.polling(none_stop=True)
    except Exception as e:
        print(f"Ошибка при запуске бота: {e}")
        print("Проверьте токен и подключение к интернету.")
