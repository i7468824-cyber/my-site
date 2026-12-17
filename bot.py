import asyncio
import time
import os
import threading
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
import staypresent

TOKEN = os.environ.get("TELEGRAM_TOKEN")
ADMIN_ID = int(os.environ.get("ADMIN_ID", "0"))
PASS_SCORE = 25
TIME_LIMIT = 300

bot = Bot(token=TOKEN)
dp = Dispatcher(storage=MemoryStorage())

TESTS = {
    "ga": {
        "title": "Тест на Главного админа",
        "questions": [
            ("Что означает Warn?", ["Предупреждение", "Бан", "Мут"], 0),
            ("Сколько Warn ведёт к автобану на 10 дней?", ["1", "2", "3"], 2),
            ("Наказание за обычный DM?", ["Jail 90 минут", "Warn", "Mute 30 минут"], 0),
            ("Что такое TK?", ["Убийство союзника без IC-причины", "Убийство врага", "Взлом аккаунта"], 0),
            ("Наказание за Mass DM?", ["Warn / Ban 3–7 дней", "Jail 30 минут", "Mute 60 минут"], 0),
            ("Что такое SK?", ["Убийство на спавне/титуле", "Спам в чате", "Обман"], 0),
            ("Наказание за MG?", ["Mute 30 минут", "Jail 90 минут", "Ban 7 дней"], 0),
            ("Что такое NonRP Drive?", ["Вождение в невозможных условиях", "Гонка", "Дрифт"], 0),
            ("Наказание за NonRP Drive?", ["Jail 30 минут", "Warn", "PermBan"], 0),
            ("Что такое DB?", ["Убийство транспортом без IC-причины", "Убийство из оружия", "Обман"], 0),
        ],
    },
    "spec": {
        "title": "Тест на спец админа",
        "questions": [
            ("Чем занимается техспец?", ["Анализирует логи", "Выдаёт баны", "Проводит собеседования"], 0),
            ("Что такое махинации?", ["Грубые нарушения правил", "Обычный DM", "Оскорбление"], 0),
            ("Что проверяет техспец при сливе склада?", ["Логи склада и увольнений", "Только чат", "Ничего"], 0),
            ("Наказание за читерство?", ["Ban 15–30 дней / PermBan", "Mute 30 минут", "Jail 60 минут"], 0),
            ("Что такое логи?", ["Записи действий игрока", "Чат", "Форум"], 0),
            ("Что проверяет техспец при DM?", ["Логи урона и чата", "Только видео", "Ничего"], 0),
            ("Что такое OOC-обман?", ["Обман вне роли", "Обман в роли", "Шутка"], 0),
            ("Что проверяет техспец при OOC-обмане?", ["Логи чата и транзакций", "Только скриншоты", "Ничего"], 0),
            ("Что такое баг?", ["Ошибка игры", "Чит", "Макрос"], 0),
            ("Как отличить случайный баг от умышленного?", ["По повторяемости и сокрытию", "По цвету", "По времени"], 0),
        ],
    },
    "curator": {
        "title": "Тест на Куратора админов",
        "questions": [
            ("Чем занимается куратор админов?", ["Контролирует работу админов", "Банит игроков", "Проводит собеседования"], 0),
            ("Что такое субординация?", ["Подчинение по должности", "Дружба", "Шутка"], 0),
            ("Что делать при нарушении админа?", ["Зафиксировать и передать", "Забанить", "Игнорировать"], 0),
            ("Что такое регламент?", ["Правила работы", "Шутка", "Чат"], 0),
            ("Что такое отчётность?", ["Сдача отчётов", "Шутка", "Чат"], 0),
            ("Что такое проверка знаний админов?", ["Тестирование", "Шутка", "Чат"], 0),
            ("Что такое наставничество?", ["Обучение новичков", "Шутка", "Чат"], 0),
            ("Что такое дисциплина?", ["Соблюдение правил", "Шутка", "Чат"], 0),
            ("Что такое конфликт интересов?", ["Личная выгода", "Шутка", "Чат"], 0),
            ("Что делать при конфликте админов?", ["Разобрать и решить", "Забанить", "Игнорировать"], 0),
        ],
    },
    "team": {
        "title": "Тест на Команду проекта",
        "questions": [
            ("Что такое команда проекта?", ["Управляющий состав", "Игроки", "Фракция"], 0),
            ("Что такое субординация?", ["Подчинение", "Шутка", "Чат"], 0),
            ("Что такое устав проекта?", ["Основные правила", "Шутка", "Чат"], 0),
            ("Что такое регламент?", ["Правила работы", "Шутка", "Чат"], 0),
            ("Что такое стратегия?", ["План развития", "Шутка", "Чат"], 0),
            ("Что такое тактика?", ["Способы достижения", "Шутка", "Чат"], 0),
            ("Что такое анализ?", ["Изучение", "Шутка", "Чат"], 0),
            ("Что такое отчётность?", ["Сдача отчётов", "Шутка", "Чат"], 0),
            ("Что такое контроль?", ["Проверка", "Шутка", "Чат"], 0),
            ("Что такое мотивация?", ["Стимулирование", "Шутка", "Чат"], 0),
        ],
    },
    "chief": {
        "title": "Тест на Главного следящего",
        "questions": [
            ("Чем занимается главный следящий?", ["Контролирует следящих", "Банит игроков", "Проводит собеседования"], 0),
            ("Что такое следящий?", ["Контролирующий фракцию", "Игрок", "Админ"], 0),
            ("Что такое субординация?", ["Подчинение", "Шутка", "Чат"], 0),
            ("Что такое регламент?", ["Правила", "Шутка", "Чат"], 0),
            ("Что такое отчётность?", ["Сдача отчётов", "Шутка", "Чат"], 0),
            ("Что такое проверка знаний?", ["Тест", "Шутка", "Чат"], 0),
            ("Что такое наставничество?", ["Обучение", "Шутка", "Чат"], 0),
            ("Что такое дисциплина?", ["Соблюдение правил", "Шутка", "Чат"], 0),
            ("Что такое конфликт интересов?", ["Личная выгода", "Шутка", "Чат"], 0),
            ("Что делать при конфликте?", ["Разобрать", "Забанить", "Игнорировать"], 0),
        ],
    },
}

candidate_counter = 0

class Quiz(StatesGroup):
    answering = State()

@dp.message(Command("start"))
async def start(message: Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Тест на Главного админа", callback_data="test:ga")],
        [InlineKeyboardButton(text="Тест на спец админа", callback_data="test:spec")],
        [InlineKeyboardButton(text="Тест на Куратора админов", callback_data="test:curator")],
        [InlineKeyboardButton(text="Тест на Команду проекта", callback_data="test:team")],
        [InlineKeyboardButton(text="Тест на Главного следящего", callback_data="test:chief")],
    ])
    await message.answer("Выбери тест:", reply_markup=kb)

@dp.callback_query(F.data.startswith("test:"))
async def choose_test(callback: CallbackQuery, state: FSMContext):
    global candidate_counter
    candidate_counter += 1
    key = callback.data.split(":")[1]
    test = TESTS[key]
    await state.update_data(
        key=key,
        index=0,
        score=0,
        start_time=time.time(),
        candidate_id=candidate_counter,
        user_id=callback.from_user.id,
        username=callback.from_user.username or callback.from_user.full_name,
    )
    await state.set_state(Quiz.answering)
    await callback.message.edit_text(f"<b>{test['title']}</b>\nВопрос 1 из {len(test['questions'])}")
    await send_question(callback.message, state)

async def send_question(message: Message, state: FSMContext):
    data = await state.get_data()
    test = TESTS[data["key"]]
    idx = data["index"]
    q, options, _ = test["questions"][idx]
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=opt, callback_data=f"ans:{i}")] for i, opt in enumerate(options)
    ])
    await message.answer(f"{idx + 1}. {q}", reply_markup=kb)

@dp.callback_query(F.data.startswith("ans:"))
async def answer(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    test = TESTS[data["key"]]
    idx = data["index"]
    chosen = int(callback.data.split(":")[1])
    q, options, correct = test["questions"][idx]
    score = data["score"] + (1 if chosen == correct else 0)
    idx += 1

    elapsed = time.time() - data["start_time"]
    if idx >= len(test["questions"]) or elapsed >= TIME_LIMIT:
        await finish(callback, state, score, elapsed)
        return

    await state.update_data(index=idx, score=score)
    await callback.message.edit_text(f"Вопрос {idx + 1} из {len(test['questions'])}")
    await send_question(callback.message, state)

async def finish(callback: CallbackQuery, state: FSMContext, score: int, elapsed: float):
    data = await state.get_data()
    test = TESTS[data["key"]]
    total = len(test["questions"])
    passed = score >= PASS_SCORE
    mins, secs = divmod(int(elapsed), 60)

    await callback.message.edit_text(
        f"<b>Результат</b>\n"
        f"Правильных: <b>{score} из {total}</b>\n"
        f"Время: {mins}:{secs:02d}\n"
        f"{'✅ Тест пройден' if passed else '❌ Тест не пройден'}"
    )

    admin_kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Принять", callback_data=f"approve:{data['candidate_id']}:{data['user_id']}")],
        [InlineKeyboardButton(text="❌ Отказать", callback_data=f"reject:{data['candidate_id']}:{data['user_id']}")],
    ])
    await bot.send_message(
        ADMIN_ID,
        f"<b>Кандидат #{data['candidate_id']}</b>\n"
        f"Тест: {test['title']}\n"
        f"Результат: <b>{score}/{total}</b>\n"
        f"Время: {mins}:{secs:02d}\n"
        f"Пользователь: @{data['username']} (ID: {data['user_id']})",
        reply_markup=admin_kb
    )
    await state.clear()

@dp.callback_query(F.data.startswith("approve:"))
async def approve(callback: CallbackQuery):
    _, cid, uid = callback.data.split(":")
    await callback.message.edit_text(callback.message.text + "\n\n✅ <b>Принят</b>")
    await bot.send_message(int(uid), f"✅ Вы приняты! Кандидат #{cid}")

@dp.callback_query(F.data.startswith("reject:"))
async def reject(callback: CallbackQuery):
    _, cid, uid = callback.data.split(":")
    await callback.message.edit_text(callback.message.text + "\n\n❌ <b>Отказано</b>")
    await bot.send_message(int(uid), f"❌ Вам отказано. Кандидат #{cid}")

async def main():
    await dp.start_polling(bot)

def run_bot():
    asyncio.run(main())

if __name__ == "__main__":
    threading.Thread(target=run_bot, daemon=True).start()
    staypresent.run(host="0.0.0.0", port=int(os.environ.get("PORT", 8080)))
