from telebot import TeleBot, types
import json
import os

TOKEN = "8635033660:AAHVmNZYdgEM6wWIFAJ4JgODwiyMogvHjzU"
ADMIN_ID = 6696199952  # o'zingni ID

bot = TeleBot(TOKEN)

FILE = "queue.json"

# 🧾 XIZMATLAR
SERVICES = [
    "🦷 Tish davolash",
    "🪥 Plomba qilish",
    "😁 Oqartirish",
    "🦷 Tish olish",
    "💬 Bepul maslahat"
]


# 📂 LOAD
def load():
    if os.path.exists(FILE):
        return json.load(open(FILE, "r", encoding="utf-8"))
    return []


# 💾 SAVE
def save(data):
    json.dump(data, open(FILE, "w", encoding="utf-8"), indent=2)


# 🎛 MAIN MENU
def menu():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row("➕ Navbatga yozilish")
    kb.row("📊 Navbatni ko‘rish")
    kb.row("👨‍⚕️ Admin panel")
    return kb


# 👨‍⚕️ ADMIN MENU
def admin_menu():
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row("➡ Keyingi bemor")
    kb.row("❌ O‘chirish")
    kb.row("🔙 Orqaga")
    return kb


# 🚀 START MESSAGE
@bot.message_handler(commands=['start'])
def start(msg):
    bot.send_message(
        msg.chat.id,
        "🦷 Assalomu alaykum!\n\n"
        "👨‍⚕️ Siz *Stomatolog Begzod Clinic* botidasiz\n\n"
        "📌 Bizning xizmatlar:\n"
        "• Tish davolash\n"
        "• Plomba qilish\n"
        "• Oqartirish\n"
        "• Tish olish\n"
        "• Bepul maslahat\n\n"
        "👇 Tugmalardan foydalaning",
        parse_mode="Markdown",
        reply_markup=menu()
    )


# ➕ NAVBATGA YOZILISH
@bot.message_handler(func=lambda m: m.text == "➕ Navbatga yozilish")
def choose_service(msg):
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)

    for s in SERVICES:
        kb.row(s)

    msg = bot.send_message(msg.chat.id, "🧾 Xizmatni tanlang:", reply_markup=kb)
    bot.register_next_step_handler(msg, ask_name)


def ask_name(msg):
    service = msg.text

    msg = bot.send_message(msg.chat.id, "👤 Ismingizni yozing:")
    bot.register_next_step_handler(msg, save_user, service)


def save_user(msg, service):
    data = load()

    user = {
        "id": msg.from_user.id,
        "chat_id": msg.chat.id,
        "name": msg.text,
        "service": service
    }

    data.append(user)
    save(data)

    bot.send_message(
        msg.chat.id,
        f"✅ Siz navbatga yozildingiz!\n🧾 Xizmat: {service}",
        reply_markup=menu()
    )


# 📊 NAVBAT KO‘RISH
@bot.message_handler(func=lambda m: m.text == "📊 Navbatni ko‘rish")
def show(msg):
    data = load()

    if not data:
        return bot.send_message(msg.chat.id, "📭 Navbat hozircha bo‘sh")

    text = "📊 NAVBAT:\n\n"

    for i, u in enumerate(data, 1):
        text += f"{i}. {u['name']} — {u['service']}\n"

    text += f"\n👨‍⚕️ Hozir: {data[0]['name']}"

    bot.send_message(msg.chat.id, text)


# 👨‍⚕️ ADMIN PANEL
@bot.message_handler(func=lambda m: m.text == "👨‍⚕️ Admin panel")
def admin(msg):
    if msg.from_user.id != ADMIN_ID:
        return bot.send_message(msg.chat.id, "❌ Ruxsat yo‘q")

    bot.send_message(msg.chat.id, "👨‍⚕️ Admin panel", reply_markup=admin_menu())


# 🔙 ORQAGA
@bot.message_handler(func=lambda m: m.text == "🔙 Orqaga")
def back(msg):
    bot.send_message(msg.chat.id, "🏠 Asosiy menu", reply_markup=menu())


# ➡ KEYINGI BEMOR
@bot.message_handler(func=lambda m: m.text == "➡ Keyingi bemor")
def next_patient(msg):
    if msg.from_user.id != ADMIN_ID:
        return

    data = load()

    if not data:
        return bot.send_message(msg.chat.id, "📭 Navbat bo‘sh")

    user = data.pop(0)
    save(data)

    # 📩 userga xabar
    bot.send_message(
        user["chat_id"],
        "🔔 Sizning navbatingiz keldi!\n🦷 Klinikaga kirishingiz mumkin."
    )

    bot.send_message(msg.chat.id, f"➡ Chaqirildi: {user['name']}")


# ❌ O‘CHIRISH
@bot.message_handler(func=lambda m: m.text == "❌ O‘chirish")
def delete(msg):
    if msg.from_user.id != ADMIN_ID:
        return

    data = load()

    if not data:
        return bot.send_message(msg.chat.id, "📭 Bo‘sh")

    text = "❌ O‘chirish uchun raqamni yozing:\n\n"

    for i, u in enumerate(data, 1):
        text += f"{i}. {u['name']} — {u['service']}\n"

    msg = bot.send_message(msg.chat.id, text)
    bot.register_next_step_handler(msg, delete_user)


def delete_user(msg):
    try:
        idx = int(msg.text) - 1
        data = load()

        removed = data.pop(idx)
        save(data)

        bot.send_message(msg.chat.id, f"❌ O‘chirildi: {removed['name']}")

    except:
        bot.send_message(msg.chat.id, "❌ Xato raqam")


bot.polling()