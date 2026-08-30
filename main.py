import os
import random
import sqlite3
import asyncio
import threading
from flask import Flask
from telebot.async_telebot import AsyncTeleBot
from telebot import types
from openai import OpenAI

# --- Setup ---
TOKEN = os.environ['BOT_TOKEN']
HF_TOKEN = os.environ['HF_TOKEN']
bot = AsyncTeleBot(TOKEN)
app = Flask(__name__)

client = OpenAI(baseURL="https://router.huggingface.co/v1", apiKey=HF_TOKEN)

# Game State
games = {}

# --- Database ---
def init_db():
    conn = sqlite3.connect('leaderboard.db')
    conn.execute('''CREATE TABLE IF NOT EXISTS stats 
                    (user_id INTEGER PRIMARY KEY, username TEXT, points INTEGER, 
                     games_played INTEGER, wins INTEGER, correct_answers INTEGER, max_streak INTEGER)''')
    conn.commit()
    conn.close()

init_db()

# --- Logic ---
def scramble(word):
    chars = list(word.upper())
    random.shuffle(chars)
    return " ".join(chars)

# --- Bot Handlers ---
@bot.message_handler(commands=['start', 'help'])
async def send_help(message):
    await bot.reply_to(message, "🎮 WORD BATTLE HELP\n\n1️⃣ /play to create a game\n2️⃣ Players press Join\n3️⃣ Start Game\n4️⃣ First correct answer wins!")

@bot.message_handler(commands=['play'])
async def create_game(message):
    chat_id = message.chat.id
    games[chat_id] = {'players': {}, 'status': 'lobby', 'round': 0, 'scores': {}, 'streaks': {}}
    
    markup = types.InlineKeyboardMarkup()
    markup.add(types.InlineKeyboardButton("🎮 Join Game", callback_data="join"))
    markup.add(types.InlineKeyboardButton("🚀 Start Game", callback_data="start"))
    
    await bot.send_message(chat_id, "🎮 WORD BATTLE\n\nWaiting for players...", reply_markup=markup)

@bot.callback_query_handler(func=lambda call: True)
async def callback_query(call):
    chat_id = call.message.chat.id
    user = call.from_user
    
    if call.data == "join":
        if chat_id in games and games[chat_id]['status'] == 'lobby':
            games[chat_id]['players'][user.id] = user.username or user.first_name
            await bot.answer_callback_query(call.id, "Joined!")
    
    elif call.data == "start":
        if chat_id in games and len(games[chat_id]['players']) >= 2:
            games[chat_id]['status'] = 'playing'
            await run_game(chat_id)

async def run_game(chat_id):
    # Logic to fetch word via Hugging Face would go here
    words = ["ANIMAL", "PLANET", "GARDEN", "WINDOW", "KNOWLEDGE"]
    word = random.choice(words)
    scrambled = scramble(word)
    
    await bot.send_message(chat_id, f"🔀 SCRAMBLE\n\n👉 {scrambled}\n\n⏱️ 10 seconds!")
    
    # Simple timer/wait implementation
    await asyncio.sleep(10)
    # Check for winner logic here...

@app.route('/')
def home(): return "Bot is running!"

if __name__ == "__main__":
    threading.Thread(target=lambda: app.run(host="0.0.0.0", port=8080)).start()
    import asyncio
    asyncio.run(bot.infinity_polling())
