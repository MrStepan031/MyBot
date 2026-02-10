import os
from flask import Flask
from threading import Thread
import telebot
from dotenv import load_dotenv
from g4f.client import Client


app = Flask('')

@app.route('/')
def home():
    return "Бот работает 24/7!"

def run():
    port = int(os.environ.get("PORT", 8080))
    app.run(host='0.0.0.0', port=port)

def keep_alive():
    t = Thread(target=run)
    t.start()


load_dotenv()

# Твой токен
TOKEN = os.getenv("BOT_TOKEN")
bot=telebot.TeleBot(TOKEN)
client=Client()


ALLOWED_USERS = [1160072955] # Твой ID и ID друзей

@bot.message_handler(func=lambda message: message.from_user.id not in ALLOWED_USERS)
def access_denied(message):
    bot.reply_to(message, "Извините, у вас нет доступа к этому боту.")


# ID твоего канала (замени на свой)
CHANNEL_ID = "@MrStepanLive" 

@bot.message_handler(commands=['post'])
def post_to_channel(message):
    # Бот возьмет текст, который ты написал после команды /post
    text_to_send = message.text.replace("/post ", "")
    
    if text_to_send == "/post":
        bot.reply_to(message, "Напиши текст после команды, например: /post Всем привет!")
        return

    try:
        # Основная команда для публикации
        bot.send_message(CHANNEL_ID, text_to_send)
        bot.reply_to(message, "✅ Пост опубликован в канале!")
    except Exception as e:
        bot.reply_to(message, f"❌ Ошибка: проверь, является ли бот админом. {e}")


# Словарь для хранения истории: {user_id: [список сообщений]}
user_history = {}

@bot.message_handler(commands=['start'])
def start(message):
    user_history[message.chat.id] = [] # Очищаем историю при старте
    bot.reply_to(message, "Привет 𝑀𝓇𝒮𝓉𝑒𝓅𝒶𝓃! О чем пообщаемся?")

@bot.message_handler(commands=['clear'])
def clear_history(message):
    user_history[message.chat.id] = []
    bot.reply_to(message, "История нашего общения стерта. Начинаем с чистого листа!")

@bot.message_handler(content_types=['text'])
def handle_ai_with_memory(message):
    user_id = message.chat.id
    
    # Если пользователя еще нет в базе, создаем ему пустую историю
    if user_id not in user_history:
        user_history[user_id] = []

    # Добавляем сообщение пользователя в историю
    user_history[user_id].append({"role": "user", "content": message.text})
    
    # Ограничиваем память (например, последние 10 сообщений), чтобы не перегружать ИИ
    if len(user_history[user_id]) > 10:
        user_history[user_id] = user_history[user_id][-10:]

    bot.send_chat_action(user_id, 'typing')

    try:
        # Отправляем ВСЮ историю сообщений
        response = client.chat.completions.create(
    model="gpt-4", # Или "gpt-3.5-turbo"
    messages=user_history[user_id],
    provider=None # Библиотека сама выберет работающий бесплатный сервер
)
        
        
        answer = response.choices[0].message.content
        
        # Добавляем ответ ИИ в историю, чтобы он помнил свои слова
        user_history[user_id].append({"role": "assistant", "content": answer})
        
        bot.reply_to(message, answer)
        
    except Exception as e:
        bot.reply_to(message, "Произошла ошибка, но я всё еще на связи!")
        print(f"Ошибка: {e}")

if __name__ == "__main__":
    keep_alive()
    print("Умный бот с памятью запущен...")
    bot.infinity_polling()