import asyncio
import random
import logging
import os
from dotenv import load_dotenv

from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command, CommandObject
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import InlineKeyboardButton, CallbackQuery, Message
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext

# --- КОНФІГУРАЦІЯ ---
# Завантажуємо змінні оточення з .env файлу (якщо він існує)
load_dotenv()

# Отримуємо токен з змінних оточення
BOT_TOKEN = os.getenv("BOT_TOKEN")

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN не знайдено! Створіть .env файл або встановіть змінну оточення BOT_TOKEN")

# Налаштування логування
logging.basicConfig(level=logging.INFO)

# Ініціалізація бота
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# --- СТАНИ (FSM) ---
class GameState(StatesGroup):
    waiting_for_room_code = State()  # Стан, коли бот чекає код від юзера

# --- БАЗА ДАНИХ (В пам'яті) ---
games = {}

# --- СПИСКИ СЛІВ ---
WORDS_DB = {
    "professions": {
        "easy": [
            "Лікар", "Медсестра", "Стоматолог", "Фармацевт", "Ветеринар", "Вчитель", "Кухар", "Пекар", 
            "Кондитер", "Офіціант", "Бармен", "Бариста", "Продавець", "Касир", "Консультант", "Менеджер", 
            "Адміністратор", "Секретар", "Бухгалтер", "Юрист", "Охоронець", "Прибиральник", "Двірник", 
            "Водій", "Таксист", "Курєр", "Листоноша", "Поліцейський", "Пожежник", "Рятувальник", 
            "Військовий", "Перукар", "Косметолог", "Швачка", "Кравець", "Будівельник", "Електрик", 
            "Сантехнік", "Маляр", "Зварювальник", "Механік", "Автомеханік", "Фермер", "Садівник", 
            "Тракторист", "Програміст", "Дизайнер", "Фотограф"
        ],
        "hard": [
            "Фельдшер", "Провізор", "Лаборант", "Терапевт", "Комірник", "Експедитор", "Логіст", "Диспетчер", 
            "Сортувальник", "Пакувальник", "Вантажник", "Оператор", "Друкар", "Кондуктор", "Машиніст", 
            "Крановик", "Муляр", "Тесля", "Столяр", "Штукатур", "Плиточник", "Покрівельник", "Монтажник", 
            "Слюсар", "Токар", "Фрезерувальник", "Скляр", "Каменяр", "Бетоняр", "Арматурник", 
            "Електромонтер", "Газівник", "Пічник", "Ремонтник", "Митник", "Прикордонник", "Агроном", 
            "Комбайнер", "Пасічник", "Лісник", "Редактор", "Перекладач", "Журналіст", "Маркетолог", 
            "Тестувальник", "Аналітик"
        ]
    },
    "hobbies": {
        "easy": [
            "Футбол", "Баскетбол", "Волейбол", "Теніс", "Бадмінтон", "Плавання", "Біг", "Йога", "Танці", 
            "Фітнес", "Туризм", "Похід", "Велосипед", "Ролики", "Лижі", "Ковзани", "Риболовля", "Полювання", 
            "Садівництво", "Городництво", "Кулінарія", "Випічка", "Читання", "Малювання", "Спів", "Гітара", 
            "Піаніно", "Фотографія", "Кіно", "Серіали", "Ігри", "Шахи", "Карти", "Доміно", "Колекціонування", 
            "Блогінг", "В’язання", "Вишивання", "Шиття", "Прибирання"
        ],
        "hard": [
            "Плетіння", "Бісероплетіння", "Макраме", "Декупаж", "Скрапбукінг", "Організація", "Каліграфія", 
            "Кераміка", "Ліплення", "Різьблення", "Гравіювання", "Витинанка", "Ремонт", "Реставрація", 
            "Моделювання", "Конструювання", "Радіоаматорство", "Електроніка", "Паяння", "Акваріумістика", 
            "Кінологія", "Квітникарство", "Суші", "Бариста", "Коктейлі", "Гриль", "Пікнік", "Пазли", 
            "Кросворди", "Судоку", "Настолки", "Стріми", "Косплей", "Театр", "Астрономія", "Скелелазіння", 
            "Каякінг", "Серфінг", "Бокс"
        ]
    }
}

# --- КЛАВІАТУРИ ---

def main_menu_kb():
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🆕 Створити кімнату", callback_data="create_room"))
    builder.row(InlineKeyboardButton(text="🔑 Ввести код", callback_data="enter_code"))
    return builder.as_markup()

def lobby_kb(room_id, is_admin):
    builder = InlineKeyboardBuilder()
    if is_admin:
        builder.row(InlineKeyboardButton(text="💼 Професії", callback_data=f"sel_cat:professions:{room_id}"))
        builder.row(InlineKeyboardButton(text="🎨 Хобі", callback_data=f"sel_cat:hobbies:{room_id}"))
        builder.row(InlineKeyboardButton(text="💥 Розпустити", callback_data=f"delete_room:{room_id}"))
    else:
        builder.row(InlineKeyboardButton(text="🚪 Вийти", callback_data=f"leave_room:{room_id}"))
    builder.row(InlineKeyboardButton(text="🔄 Оновити список", callback_data=f"refresh:{room_id}"))
    return builder.as_markup()

def difficulty_kb(category, room_id):
    builder = InlineKeyboardBuilder()
    builder.row(InlineKeyboardButton(text="🟢 Легко", callback_data=f"start_game:{category}:easy:{room_id}"))
    builder.row(InlineKeyboardButton(text="🔴 Важко", callback_data=f"start_game:{category}:hard:{room_id}"))
    builder.row(InlineKeyboardButton(text="⬅️ Назад", callback_data=f"back_to_lobby:{room_id}"))
    return builder.as_markup()

def post_game_kb(room_id, topic_display=""):
    builder = InlineKeyboardBuilder()
    # Кнопка для швидкого перезапуску з тими ж налаштуваннями
    builder.row(InlineKeyboardButton(text=f"🔄 Продовжити ({topic_display})", callback_data=f"restart_same:{room_id}"))
    # Кнопка для повернення до вибору теми
    builder.row(InlineKeyboardButton(text="⚙️ Змінити налаштування", callback_data=f"back_to_lobby:{room_id}"))
    # Кнопка видалення
    builder.row(InlineKeyboardButton(text="❌ Завершити гру", callback_data=f"delete_room:{room_id}"))
    return builder.as_markup()

# --- ДОПОМІЖНА ФУНКЦІЯ ВХОДУ ---
async def join_logic(message: Message, room_id: str):
    if room_id in games:
        games[room_id]['players'][message.from_user.id] = message.from_user.full_name
        
        # Відповідь користувачу (HTML)
        await message.answer(
            f"✅ Ви успішно приєдналися до кімнати <code>{room_id}</code>!",
            reply_markup=lobby_kb(room_id, False),
            parse_mode="HTML"
        )
        
        # Сповіщення адміна
        try:
            admin_id = games[room_id]['admin_id']
            if admin_id != message.from_user.id:
                await bot.send_message(
                    admin_id, 
                    f"👤 <b>{message.from_user.full_name}</b> приєднався!",
                    parse_mode="HTML"
                )
        except: pass
    else:
        await message.answer("❌ Кімнату не знайдено. Перевір код.")

# --- ОБРОБНИКИ КОМАНД ---

@dp.message(Command("start"))
async def start_handler(message: Message, command: CommandObject):
    # Якщо перейшли за посиланням t.me/bot?start=room_1234
    if command.args and command.args.startswith("room_"):
        room_id = command.args.split("_")[1]
        await join_logic(message, room_id)
        return

    # Звичайний старт
    await message.answer(
        "🕵️ <b>Вітаю у грі 'Шпигун'!</b>\n\n"
        "Створи кімнату або приєднайся до друзів.",
        reply_markup=main_menu_kb(),
        parse_mode="HTML"
    )

@dp.message(Command("join"))
async def join_command(message: Message, command: CommandObject):
    if not command.args:
        await message.answer("❌ Введи код. Наприклад: <code>/join 1234</code>", parse_mode="HTML")
        return
    await join_logic(message, command.args.strip())

# --- FSM: ВХІД ЧЕРЕЗ КНОПКУ ---

@dp.callback_query(F.data == "enter_code")
async def ask_code(callback: CallbackQuery, state: FSMContext):
    await state.set_state(GameState.waiting_for_room_code)
    await callback.message.answer("⌨️ Введи 4-значний код кімнати:")
    await callback.answer()

@dp.message(GameState.waiting_for_room_code)
async def process_code(message: Message, state: FSMContext):
    room_id = message.text.strip()
    await state.clear() # Скидаємо стан
    await join_logic(message, room_id)

# --- ЛОГІКА КІМНАТ ---

@dp.callback_query(F.data == "create_room")
async def create_room(callback: CallbackQuery):
    room_id = str(random.randint(1000, 9999))
    
    # Створюємо нову гру в базі даних
    games[room_id] = {
        'admin_id': callback.from_user.id,
        'players': {callback.from_user.id: callback.from_user.full_name},
        'last_category': None,
        'last_difficulty': None,
        'used_words': []
    }
    
    me = await bot.get_me()
    link = f"https://t.me/{me.username}?start=room_{room_id}"
    
    text = (
        f"📦 <b>Кімната створена!</b>\n"
        f"Код: <code>{room_id}</code>\n\n"
        f"🔗 Посилання: {link}"
    )
    
    await callback.message.answer(text, parse_mode="HTML")
    # Одразу показуємо лобі
    await callback.message.answer("Налаштування:", reply_markup=lobby_kb(room_id, True))
    await callback.answer()

@dp.callback_query(F.data.startswith("sel_cat:"))
async def select_category(callback: CallbackQuery):
    _, category, room_id = callback.data.split(":")
    
    cat_names = {"professions": "Професії", "hobbies": "Хобі"}
    cat_display = cat_names.get(category, category)
    
    await callback.message.edit_text(
        f"Категорія: <b>{cat_display}</b>\nОбери складність:",
        reply_markup=difficulty_kb(category, room_id),
        parse_mode="HTML"
    )
    await callback.answer()

@dp.callback_query(F.data.startswith("back_to_lobby:"))
async def back_to_lobby(callback: CallbackQuery):
    room_id = callback.data.split(":")[1]
    game = games.get(room_id)
    if not game: return
    
    names = "\n".join([f"👤 {n}" for n in game['players'].values()])
    text = f"📦 Кімната <code>{room_id}</code>\nГравці ({len(game['players'])}):\n{names}"
    
    await callback.message.edit_text(text, reply_markup=lobby_kb(room_id, True), parse_mode="HTML")
    await callback.answer()

@dp.callback_query(F.data.startswith("start_game:"))
async def start_game(callback: CallbackQuery):
    _, category, difficulty, room_id = callback.data.split(":")
    
    if room_id not in games:
        return await callback.answer("Гра не знайдена.", show_alert=True)

    # Зберігаємо параметри
    games[room_id]['last_category'] = category
    games[room_id]['last_difficulty'] = difficulty
    games[room_id]['used_words'] = [] # Нова категорія - очищаємо використані слова

    # Вибираємо слово
    words = WORDS_DB[category][difficulty]
    word = random.choice(words)
    games[room_id]['used_words'].append(word)
    
    topic_display = f"{category}/{difficulty}"
    await run_game_logic(room_id, word, topic_display)
    await callback.answer()

@dp.callback_query(F.data.startswith("restart_same:"))
async def restart_same(callback: CallbackQuery):
    room_id = callback.data.split(":")[1]
    game = games.get(room_id)
    
    if not game or not game['last_category']:
        return await callback.answer("Помилка даних.", show_alert=True)
        
    cat = game['last_category']
    diff = game['last_difficulty']
    used = game['used_words']
    
    all_words = WORDS_DB[cat][diff]
    available = [w for w in all_words if w not in used]
    
    if not available:
        available = all_words
        game['used_words'] = []
        await callback.answer("Слова пішли по колу!", show_alert=True)
        
    word = random.choice(available)
    game['used_words'].append(word)
    
    await callback.message.answer("🔄 <b>Новий раунд!</b>", parse_mode="HTML")
    await run_game_logic(room_id, word, f"{cat}/{diff}")
    await callback.answer()

# --- ГОЛОВНА ЛОГІКА ГРИ ---
async def run_game_logic(room_id, word, topic_display):
    game = games[room_id]
    players = list(game['players'].keys())
    
    # ⚠️ ДЛЯ ТЕСТІВ: зміни 1 на 3
    if len(players) < 1: 
        await bot.send_message(game['admin_id'], "⚠️ Мало гравців!")
        return

    spy = random.choice(players)
    
    # Розсилка ролей
    for pid in players:
        try:
            if pid == spy:
                await bot.send_message(pid, "🕵️ <b>ТИ ШПИГУН!</b>\nВгадай тему.", parse_mode="HTML")
            else:
                # tg-spoiler ховає слово за "шумом", треба натиснути, щоб побачити
                await bot.send_message(pid, f"📍 Тема: {topic_display}\nСлово: <tg-spoiler>{word}</tg-spoiler>", parse_mode="HTML")
        except: pass

    # Панель Адміна
    await bot.send_message(
        game['admin_id'],
        f"✅ <b>Раунд почався!</b>",
        reply_markup=post_game_kb(room_id, topic_display),
        parse_mode="HTML"
    )

# --- ДОДАТКОВІ ФУНКЦІЇ ---

@dp.callback_query(F.data.startswith("refresh:"))
async def refresh(callback: CallbackQuery):
    room_id = callback.data.split(":")[1]
    game = games.get(room_id)
    if game:
        names = "\n".join([f"👤 {n}" for n in game['players'].values()])
        is_admin = (callback.from_user.id == game['admin_id'])
        text = f"📦 Кімната <code>{room_id}</code>\nГравці:\n{names}"
        await callback.message.edit_text(text, reply_markup=lobby_kb(room_id, is_admin), parse_mode="HTML")
    else:
        await callback.message.edit_text("Кімната закрита.")
    await callback.answer()

@dp.callback_query(F.data.startswith("leave_room:"))
async def leave(callback: CallbackQuery):
    room_id = callback.data.split(":")[1]
    if room_id in games:
        games[room_id]['players'].pop(callback.from_user.id, None)
        await callback.message.edit_text("Ти вийшов.")
        try:
            await bot.send_message(games[room_id]['admin_id'], f"🏃 {callback.from_user.full_name} вийшов.")
        except: pass
    await callback.answer()

@dp.callback_query(F.data.startswith("delete_room:"))
async def delete_room(callback: CallbackQuery):
    room_id = callback.data.split(":")[1]
    if room_id in games:
        del games[room_id]
        await callback.message.edit_text("🛑 Гру завершено.")
    else:
        await callback.message.edit_text("Гри вже немає.")
    await callback.answer()

async def main():
    print("Bot started...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())