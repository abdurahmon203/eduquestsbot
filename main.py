import asyncio
import random
from telebot.async_telebot import AsyncTeleBot
from telebot.types import *

from db import *

TOKEN = "8366747549:AAGe9CoKzp2ANeObB6y9v9_k2fCs5kN-kQw"
bot = AsyncTeleBot(TOKEN)

user_state = {}

TEXTS = {
    "en": {
        "choose_cat": "📚 Choose category",
        "correct": "✅ Correct",
        "wrong": "❌ Wrong",
        "result": "🎯 Result: {score}/10",
        "lang_done": "🌐 Language set: English",
        "time_up": "⏱ Time is up!",
    },
    "ru": {
        "choose_cat": "📚 Выберите категорию",
        "correct": "✅ Правильно",
        "wrong": "❌ Неправильно",
        "result": "🎯 Результат: {score}/10",
        "lang_done": "🌐 Язык установлен: Русский",
        "time_up": "⏱ Время вышло!",
    },
    "tj": {
        "choose_cat": "📚 Категорияро интихоб кунед",
        "correct": "✅ Дуруст",
        "wrong": "❌ Хато",
        "result": "🎯 Натиҷа: {score}/10",
        "lang_done": "🌐 Забон интихоб шуд: Тоҷикӣ",
        "time_up": "⏱ Вақт тамом шуд!",
    },
}


@bot.message_handler(commands=["start"])
async def start(msg):
    await register_user(msg.from_user.id, msg.from_user.first_name)
    await show_categories(msg.chat.id)


@bot.message_handler(commands=["language"])
async def language(msg):
    kb = InlineKeyboardMarkup()
    kb.add(
        InlineKeyboardButton("🇺🇸 EN", callback_data="lang_en"),
        InlineKeyboardButton("🇷🇺 RU", callback_data="lang_ru"),
        InlineKeyboardButton("🇹🇯 TJ", callback_data="lang_tj"),
    )
    await bot.send_message(msg.chat.id, "🌐 Choose language", reply_markup=kb)


@bot.callback_query_handler(func=lambda c: c.data.startswith("lang_"))
async def lang_callback(call):
    lang = call.data.split("_")[1]

    await set_lang(call.from_user.id, lang)

    await bot.answer_callback_query(call.id)
    await bot.edit_message_reply_markup(
        call.message.chat.id, call.message.message_id, reply_markup=None
    )

    await bot.send_message(call.message.chat.id, TEXTS[lang]["lang_done"])


async def show_categories(chat_id):
    lang = await get_lang(chat_id) or "en"

    categories = await get_categories()

    kb = InlineKeyboardMarkup(row_width=2)
    kb.add(
        *[
            InlineKeyboardButton(c["name"], callback_data=f"cat_{c['id']}")
            for c in categories
        ]
    )

    await bot.send_message(chat_id, TEXTS[lang]["choose_cat"], reply_markup=kb)


@bot.message_handler(commands=["quiz"])
async def quiz(msg):
    await show_categories(msg.chat.id)


@bot.callback_query_handler(func=lambda c: c.data.startswith("cat_"))
async def choose_category(call):
    cat_id = int(call.data.split("_")[1])

    questions = await get_questions(cat_id)
    random.shuffle(questions)

    user_state[call.message.chat.id] = {
        "questions": questions,
        "index": 0,
        "score": 0,
        "timer": None,
    }

    await bot.answer_callback_query(call.id)
    await send_question(call.message.chat.id)


async def send_question(chat_id):
    data = user_state.get(chat_id)
    if not data:
        return

    if data["index"] >= len(data["questions"]):
        return await finish(chat_id)

    q = data["questions"][data["index"]]

    options = [q["option1"], q["option2"], q["option3"]]
    random.shuffle(options)

    kb = InlineKeyboardMarkup()
    kb.add(
        InlineKeyboardButton(options[0], callback_data=f"ans_{options[0]}"),
        InlineKeyboardButton(options[1], callback_data=f"ans_{options[1]}"),
        InlineKeyboardButton(options[2], callback_data=f"ans_{options[2]}"),
    )

    await bot.send_message(chat_id, f"❓ {q['question']}", reply_markup=kb)

    await start_timer(chat_id)


async def start_timer(chat_id):
    data = user_state.get(chat_id)
    if not data:
        return

    if data.get("timer"):
        data["timer"].cancel()

    async def timer():
        await asyncio.sleep(60)

        if chat_id in user_state:
            lang = await get_lang(chat_id) or "en"

            await bot.send_message(chat_id, TEXTS[lang]["time_up"])

            user_state[chat_id]["index"] += 1
            await send_question(chat_id)

    task = asyncio.create_task(timer())
    user_state[chat_id]["timer"] = task


@bot.callback_query_handler(func=lambda c: c.data.startswith("ans_"))
async def handle_answer(call):
    chat_id = call.message.chat.id

    if chat_id not in user_state:
        return

    data = user_state[chat_id]
    q = data["questions"][data["index"]]

    answer = call.data.split("_", 1)[1]
    lang = await get_lang(call.from_user.id) or "en"

    if data.get("timer"):
        data["timer"].cancel()

    if answer == q["correct"]:
        data["score"] += 1
        await bot.answer_callback_query(call.id, TEXTS[lang]["correct"])
    else:
        await bot.answer_callback_query(call.id, TEXTS[lang]["wrong"])

    data["index"] += 1
    await send_question(chat_id)


async def finish(chat_id):
    data = user_state[chat_id]

    if data.get("timer"):
        data["timer"].cancel()

    await add_score(chat_id, data["score"])

    lang = await get_lang(chat_id) or "en"

    await bot.send_message(
        chat_id,
        TEXTS[lang]["result"].format(score=data["score"]),
        reply_markup=ReplyKeyboardRemove(),
    )

    del user_state[chat_id]


@bot.message_handler(commands=["tops"])
async def show_tops(msg):
    top = await get_top()

    text = "🏆 TOP PLAYERS:\n"
    for i, u in enumerate(top, 1):
        text += f"{i}. {u['first_name']} — {u['score']}\n"

    await bot.send_message(msg.chat.id, text)


@bot.message_handler(commands=["help"])
async def help_cmd(msg):
    await bot.send_message(
        msg.chat.id,
        """
📌 Commands:
/start - categories
/quiz - start quiz
/language - change language
/tops - top players
/help - help
""",
    )


async def main():
    await create_tables()
    await seed_data()
    print("Bot running...")
    await bot.infinity_polling()


asyncio.run(main())
