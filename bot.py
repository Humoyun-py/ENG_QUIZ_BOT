import asyncio
import logging
import json
import os
import datetime
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters.command import CommandStart, Command
from config import API_TOKEN, ADMINS
from state import RegistrationStates, TestStates
from keyboards import til_tanlash_keyboard, telefon_raqam_keyboard, test_tanlash_keyboard, amdin_panel_keyboard, user_panel_keyboard
from aiogram.filters.state import StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

logging.basicConfig(level=logging.INFO)

bot = Bot(token=API_TOKEN)
dp = Dispatcher(storage=MemoryStorage())

# files
BASE_DIR = os.path.dirname(__file__)
USERS_FILE = os.path.join(BASE_DIR, "users.txt")
ATTEMPTS_FILE = os.path.join(BASE_DIR, "attempts.txt")
TESTS_FILE = os.path.join(BASE_DIR, "eng_test.json")

pending_add_tests = {}  # admin_id -> test_id waiting for JSON payload

def _load_user_record(user_id: int):
    try:
        if os.path.exists(USERS_FILE):
            with open(USERS_FILE, "r", encoding="utf-8") as f:
                for line in f:
                    try:
                        rec = json.loads(line.strip())
                        if rec.get("user_id") == user_id:
                            return rec
                    except Exception:
                        continue
    except Exception:
        pass
    return None

@dp.message(CommandStart())
async def start_handler(msg: types.Message, state: FSMContext):
    registered = False
    try:
        if os.path.exists(USERS_FILE):
            with open(USERS_FILE, "r", encoding="utf-8") as f:
                for line in f:
                    try:
                        rec = json.loads(line.strip())
                        if rec.get("user_id") == msg.from_user.id:
                            registered = True
                            break
                    except Exception:
                        continue
    except Exception:
        registered = False

    ikb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📃 Testni boshlash", callback_data="start_test")],
        [InlineKeyboardButton(text="🔎 Testni tekshirish", callback_data="check_test")]
    ])

    if registered:
        await msg.answer(f"Assalomu Aleykum {msg.from_user.full_name}!\nTestni boshlash yoki tekshirish uchun tanlang:", reply_markup=ikb)
        return

    await msg.answer(f"Assalomu Aleykum English test yechish botga xush kelibsiz, {msg.from_user.full_name}\nTilni tanlang:", reply_markup=til_tanlash_keyboard)
    await state.set_state(RegistrationStates.til_tanlash)

@dp.callback_query(StateFilter(RegistrationStates.til_tanlash))
async def language_selection_handler(callbeck: types.CallbackQuery, state: FSMContext):
    tanlangan_til = callbeck.data
    await state.update_data(tanlangan_til=tanlangan_til)
    try:
        if tanlangan_til == "uz":
            await callbeck.message.answer("Ismingizni kiriting:")
        elif tanlangan_til == "ru":
            await callbeck.message.answer("Введите ваше имя:")
        elif tanlangan_til == "en":
            await callbeck.message.answer("Enter your name:")
        await state.set_state(RegistrationStates.ism)
        await callbeck.answer()
    except Exception as e:
        logging.error(f"Xatolik yuz berdi: {e}")

@dp.message(StateFilter(RegistrationStates.ism))
async def name_handler(msg: types.Message, state: FSMContext):
    await state.update_data(ism=msg.text)
    data = await state.get_data()
    til = data.get("tanlangan_til")
    if til == "uz":
        await msg.answer("Familiyangizni kiriting:")
    elif til == "ru":
        await msg.answer("Введите вашу фамилию:")
    elif til == "en":
        await msg.answer("Enter your surname:")
    await state.set_state(RegistrationStates.familiya)

@dp.message(StateFilter(RegistrationStates.familiya))
async def surname_handler(msg: types.Message, state: FSMContext):
    await state.update_data(familiya=msg.text)
    data = await state.get_data()
    til = data.get("tanlangan_til")
    if til == "uz":
        await msg.answer("Yoshingizni kiriting:")
    elif til == "ru":
        await msg.answer("Введите ваш возраст:")
    elif til == "en":
        await msg.answer("Enter your age:")
    await state.set_state(RegistrationStates.yosh)

@dp.message(StateFilter(RegistrationStates.yosh))
async def age_handler(msg: types.Message, state: FSMContext):
    await state.update_data(yosh=msg.text)
    data = await state.get_data()
    til = data.get("tanlangan_til")
    if til == "uz":
        await msg.answer(" 📞 Telefon raqamingizni kiriting:", reply_markup=telefon_raqam_keyboard)
    elif til == "ru":
        await msg.answer(" 📞 Введите ваш номер телефона:", reply_markup=telefon_raqam_keyboard)
    elif til == "en":
        await msg.answer(" 📞 Enter your phone number:", reply_markup=telefon_raqam_keyboard)
    await state.set_state(RegistrationStates.telefon_raqam)

@dp.message(StateFilter(RegistrationStates.telefon_raqam), lambda m: m.contact is not None)
async def phone_number_handler(msg: types.Message, state: FSMContext):
    await state.update_data(telefon_raqam=msg.contact.phone_number)
    data = await state.get_data()
    til = data.get("tanlangan_til")
    if til == "uz":
        await msg.answer("📃 Ro'yxatdan o'tish yakunlandi ✅. Rahmat!. Endi testni boshlashingiz mumkin.\nTestni boshlash uchun tugmani bosing", reply_markup=user_panel_keyboard)
    elif til == "ru":
        await msg.answer("📃 Регистрация завершена ✅. Спасибо!. Теперь вы можете начать тест.\nНажмите кнопку чтобы начать тест", reply_markup=user_panel_keyboard)
    elif til == "en":
        await msg.answer("📃 Registration completed ✅. Thank you! You can now start the test.\nPress button to start the test", reply_markup=user_panel_keyboard)

    user_record = {
        "user_id": msg.from_user.id,
        "ism": data.get("ism"),
        "familiya": data.get("familiya"),
        "yosh": data.get("yosh"),
        "telefon_raqam": data.get("telefon_raqam"),
        "tanlangan_til": data.get("tanlangan_til"),
        "registered_at": datetime.datetime.utcnow().isoformat()
    }
    try:
        with open(USERS_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(user_record, ensure_ascii=False) + "\n")
    except Exception:
        pass

    admin_msg = (
        f"📥 Yangi foydalanuvchi ro'yxatdan o'tdi\n\n"
        f"👤 Ism: {user_record.get('ism','-')} {user_record.get('familiya','-')}\n"
        f"🎂 Yosh: {user_record.get('yosh','-')}\n"
        f"📞 Tel: {user_record.get('telefon_raqam','-')}\n"
        f"🌐 Til: {user_record.get('tanlangan_til','-')}\n"
        f"🆔 ID: {user_record.get('user_id')}"
    )
    for admin_id in ADMINS:
        try:
            await bot.send_message(admin_id, admin_msg)
        except Exception:
            continue

    await state.clear()

@dp.message(Command("start_test"))
async def start_test_handler(msg: types.Message, state: FSMContext):
    await msg.answer("Testlarni tanlang:", reply_markup=test_tanlash_keyboard)
    await state.set_state(TestStates.test_tanlash)

@dp.callback_query(F.data == "start_test")
async def inline_start_test_handler(call: types.CallbackQuery, state: FSMContext):
    await call.message.answer("Testlarni tanlang:", reply_markup=test_tanlash_keyboard)
    await state.set_state(TestStates.test_tanlash)
    await call.answer()

@dp.callback_query(F.data == "check_test")
async def inline_check_test_handler(call: types.CallbackQuery, state: FSMContext):
    await call.message.answer("Qaysi testni tekshirmoqchisiz? Tanlang:", reply_markup=test_tanlash_keyboard)
    await state.set_state(TestStates.natija_korish)
    await call.answer()

@dp.callback_query(StateFilter(TestStates.test_tanlash))
async def test_selection_handler(callbeck: types.CallbackQuery, state: FSMContext):
    tanlangan_test = callbeck.data
    test_id = tanlangan_test.split("_")[-1]

    try:
        with open(TESTS_FILE, "r", encoding="utf-8") as f:
            all_tests = json.load(f)
    except Exception:
        await callbeck.message.answer("Testlarni yuklashda xatolik yuz berdi.")
        await callbeck.answer()
        return

    questions = all_tests.get(test_id)
    if not questions:
        await callbeck.message.answer("Ushbu test topilmadi yoki savollar mavjud emas.")
        await callbeck.answer()
        return

    await state.update_data({
        "tanlangan_test": tanlangan_test,
        "test_id": test_id,
        "questions": questions,
        "current_index": 0,
        "correct_count": 0,
        "total": len(questions),
        "answers": []
    })

    q = questions[0]
    text = f"Savol 1/{len(questions)}\n{q['question']}\n\n"
    for k, v in q["options"].items():
        text += f"{k}) {v}\n"
    await callbeck.message.answer(text)
    await state.set_state(TestStates.javob_berish)

    user_rec = _load_user_record(callbeck.from_user.id) or {}
    ism = user_rec.get("ism") or callbeck.from_user.first_name or "-"
    familiya = user_rec.get("familiya") or callbeck.from_user.last_name or "-"
    start_msg = (
        f"▶️ Test boshlandi\n\n"
        f"👤 Foydalanuvchi: {ism} {familiya}\n"
        f"🆔 ID: {callbeck.from_user.id}\n"
        f"🧾 Test raqami: {test_id}"
    )
    for admin_id in ADMINS:
        try:
            await bot.send_message(admin_id, start_msg)
        except Exception:
            continue

    await callbeck.answer()

@dp.message(StateFilter(TestStates.javob_berish))
async def answer_handler(msg: types.Message, state: FSMContext):
    data = await state.get_data()
    questions = data.get("questions", [])
    idx = data.get("current_index", 0)
    total = data.get("total", len(questions))
    correct = data.get("correct_count", 0)
    answers = data.get("answers", [])

    user_ans = msg.text.strip().lower()
    if len(questions) == 0:
        await msg.answer("Savollar mavjud emas. /start_test orqali qayta tanlang.")
        await state.clear()
        return

    if user_ans.endswith(')'):
        user_ans = user_ans[:-1].strip()
    if user_ans not in ("a", "b", "c", "d"):
        await msg.answer("Iltimos faqat a, b, c yoki d bilan javob bering.")
        return

    current_q = questions[idx]
    is_correct = user_ans == current_q.get("answer")
    if is_correct:
        correct += 1

    answers.append({
        "id": current_q.get("id"),
        "question": current_q.get("question"),
        "user_answer": user_ans,
        "correct_answer": current_q.get("answer"),
        "is_correct": is_correct,
        "options": current_q.get("options", {})
    })

    idx += 1
    await state.update_data({"current_index": idx, "correct_count": correct, "answers": answers})

    if idx < total:
        q = questions[idx]
        text = f"Savol {idx+1}/{total}\n{q['question']}\n\n"
        for k, v in q["options"].items():
            text += f"{k}) {v}\n"
        await msg.answer(text)
    else:
        wrong = total - correct
        percent = int(correct / total * 100) if total else 0

        user_rec = _load_user_record(msg.from_user.id) or {}
        ism = user_rec.get("ism") or msg.from_user.first_name or ""
        familiya = user_rec.get("familiya") or msg.from_user.last_name or ""

        correct_ids = [str(a.get("id", i+1)) for i, a in enumerate(answers) if a.get("is_correct")]
        wrong_ids = [str(a.get("id", i+1)) for i, a in enumerate(answers) if not a.get("is_correct")]
        correct_list = ", ".join(correct_ids) if correct_ids else "-"
        wrong_list = ", ".join(wrong_ids) if wrong_ids else "-"

        result_text = (
            f"Test tugadi ✅\n"
            f"👤 Foydalanuvchi: {ism} {familiya}\n"
            f"🆔 Test raqami: {data.get('test_id')}\n\n"
            f"✅ To'g'ri: {correct} (savol raqamlari: {correct_list})\n"
            f"❌ Noto'g'ri: {wrong} (savol raqamlari: {wrong_list})\n"
            f"🔣 Foiz: {percent}%"
        )

        await msg.answer(result_text)

        attempt_record = {
            "user_id": msg.from_user.id,
            "test_id": data.get("test_id"),
            "timestamp": datetime.datetime.utcnow().isoformat(),
            "total": total,
            "correct": correct,
            "wrong": wrong,
            "percent": percent,
            "correct_list": correct_list,
            "wrong_list": wrong_list
        }
        try:
            with open(ATTEMPTS_FILE, "a", encoding="utf-8") as f:
                f.write(json.dumps(attempt_record, ensure_ascii=False) + "\n")
        except Exception:
            pass

        admin_summary = (
            f"⏹ Test tugadi\n\n"
            f"👤 Foydalanuvchi: {ism} {familiya}\n"
            f"🆔 ID: {msg.from_user.id}\n"
            f"🧾 Test raqami: {data.get('test_id')}\n"
            f"✅ To'g'ri: {correct} ({correct_list})   ❌ Noto'g'ri: {wrong} ({wrong_list})   🔣 Foiz: {percent}%"
        )
        for admin_id in ADMINS:
            try:
                await bot.send_message(admin_id, admin_summary)
            except Exception:
                continue

        await state.clear()

@dp.callback_query(StateFilter(TestStates.natija_korish))
async def check_test_selection(callbeck: types.CallbackQuery, state: FSMContext):
    tanlangan_test = callbeck.data
    test_id = tanlangan_test.split("_")[-1]
    last = None
    try:
        if os.path.exists(ATTEMPTS_FILE):
            with open(ATTEMPTS_FILE, "r", encoding="utf-8") as f:
                for line in f:
                    try:
                        rec = json.loads(line.strip())
                        if rec.get("user_id") == callbeck.from_user.id and rec.get("test_id") == test_id:
                            last = rec
                    except Exception:
                        continue
    except Exception:
        last = None

    if not last:
        await callbeck.message.answer("Siz bu testni hali yechmagansiz yoki natija topilmadi.")
    else:
        await callbeck.message.answer(
            f"Oxirgi urinish:\nTest: {test_id}\nTo'g'ri: {last.get('correct')} ({last.get('correct_list')})\n"
            f"Noto'g'ri: {last.get('wrong')} ({last.get('wrong_list')})\nFoiz: {last.get('percent')}%\nVaqt: {last.get('timestamp')}"
        )

    await callbeck.answer()
    await state.clear()

@dp.message(Command("admin"), F.from_user.id.in_(ADMINS))
async def admin_panel_handler(msg: types.Message):
    await msg.answer("Xush kelibsiz, admin!\nBu yerda siz bot statistikasi va foydalanuvchilar ro'yxatini ko'rishingiz mumkin.", reply_markup=amdin_panel_keyboard)

@dp.callback_query(F.data == "user_list", F.from_user.id.in_(ADMINS))
async def admin_user_list_handler(callbeck: types.CallbackQuery):
    user_list = []
    try:
        if os.path.exists(USERS_FILE):
            with open(USERS_FILE, "r", encoding="utf-8") as f:
                for line in f:
                    try:
                        rec = json.loads(line.strip())
                        user_list.append(f"{rec.get('ism')} {rec.get('familiya')} - {rec.get('telefon_raqam')} (ID: {rec.get('user_id')})")
                    except Exception:
                        continue
    except Exception:
        pass

    if user_list:
        text = "Foydalanuvchilar ro'yxati:\n\n" + "\n".join(user_list)
    else:
        text = "Hozircha foydalanuvchilar mavjud emas."

    await callbeck.message.answer(text)
    await callbeck.answer()

@dp.callback_query(F.data == "statistics", F.from_user.id.in_(ADMINS))
async def admin_statistics_handler(callbeck: types.CallbackQuery):
    today = datetime.date.today()
    week_ago = today - datetime.timedelta(days=7)
    month_ago = today - datetime.timedelta(days=30)

    total_users = 0
    today_users = 0
    week_users = 0
    month_users = 0

    try:
        if os.path.exists(USERS_FILE):
            with open(USERS_FILE, "r", encoding="utf-8") as f:
                for line in f:
                    try:
                        rec = json.loads(line.strip())
                        total_users += 1
                        dt = rec.get("registered_at")
                        if dt:
                            reg_date = datetime.datetime.fromisoformat(dt).date()
                            if reg_date == today:
                                today_users += 1
                            if reg_date >= week_ago:
                                week_users += 1
                            if reg_date >= month_ago:
                                month_users += 1
                    except Exception:
                        continue
    except Exception:
        pass

    attempts_total = 0
    attempts_today = 0
    attempts_week = 0
    attempts_month = 0
    try:
        if os.path.exists(ATTEMPTS_FILE):
            with open(ATTEMPTS_FILE, "r", encoding="utf-8") as f:
                for line in f:
                    try:
                        rec = json.loads(line.strip())
                        attempts_total += 1
                        ts = rec.get("timestamp")
                        if ts:
                            a_date = datetime.datetime.fromisoformat(ts).date()
                            if a_date == today:
                                attempts_today += 1
                            if a_date >= week_ago:
                                attempts_week += 1
                            if a_date >= month_ago:
                                attempts_month += 1
                    except Exception:
                        continue
    except Exception:
        pass

    text = (
        f"Bot statistikasi:\n\n"
        f"Foydalanuvchilar soni: {total_users}\n"
        f"Bugun ro'yxatdan o'tganlar: {today_users}\n"
        f"So'nggi 7 kun: {week_users}\n"
        f"So'nggi 30 kun: {month_users}\n\n"
        f"Umumiy test urinishlari: {attempts_total}\n"
        f"Bugun test urinishlari: {attempts_today}\n"
        f"So'nggi 7 kun test urinishlari: {attempts_week}\n"
        f"So'nggi 30 kun test urinishlari: {attempts_month}"
    )
    await callbeck.message.answer(text)
    await callbeck.answer()

@dp.callback_query(F.data == "tests", F.from_user.id.in_(ADMINS))
async def admin_tests_handler(callbeck: types.CallbackQuery):
    test_count = 0
    try:
        if os.path.exists(TESTS_FILE):
            with open(TESTS_FILE, "r", encoding="utf-8") as f:
                all_tests = json.load(f)
                test_count = len(all_tests)
    except Exception:
        pass

    text = f"Botdagi mavjud testlar soni: {test_count}"
    await callbeck.message.answer(text)
    await callbeck.answer()

@dp.message(Command("add_test"), F.from_user.id.in_(ADMINS))
async def admin_add_test_start(msg: types.Message):
    parts = msg.text.split()
    if len(parts) < 2:
        await msg.answer("Foydalanish: /add_test <test_id>\nMasalan: /add_test 6666\nKeyin JSON array (savollar) ni yuboring.")
        return
    test_id = parts[1].strip()
    pending_add_tests[msg.from_user.id] = test_id
    await msg.answer(f"Test id {test_id} qabul qilindi. Endi ushbu admin xabariga JSON array (savollar) yuboring.\nFormat: [{'{\"id\":1, \"question\":\"...\", \"options\":{\"a\":\"..\",\"b\":\"..\",\"c\":\"..\",\"d\":\"..\"}, \"answer\":\"a\"}'} , ...]")

@dp.message(F.from_user.id.in_(ADMINS))
async def admin_receive_test_json(msg: types.Message):
    admin_id = msg.from_user.id
    if admin_id not in pending_add_tests:
        return
    test_id = pending_add_tests.pop(admin_id)
    try:
        questions = json.loads(msg.text)
        if not isinstance(questions, list):
            raise ValueError("JSON array required")
    except Exception as e:
        await msg.answer(f"JSON parse xatosi: {e}\nIltimos to'g'ri JSON array yuboring.")
        return

    try:
        if os.path.exists(TESTS_FILE):
            with open(TESTS_FILE, "r", encoding="utf-8") as f:
                all_tests = json.load(f)
        else:
            all_tests = {}
    except Exception:
        all_tests = {}

    all_tests[test_id] = questions
    try:
        with open(TESTS_FILE, "w", encoding="utf-8") as f:
            json.dump(all_tests, f, ensure_ascii=False, indent=2)
    except Exception as e:
        await msg.answer(f"Saqlashda xatolik: {e}")
        return

    await msg.answer(f"Test {test_id} saqlandi ✅. Savollar soni: {len(questions)}")

if __name__ == "__main__":
    try:
        asyncio.run(dp.start_polling(bot))
    except (KeyboardInterrupt, SystemExit):
        logging.info("Bot stopped")
