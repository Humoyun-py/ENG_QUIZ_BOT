from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton

til_tanlash_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="🇺🇿 Uzbek", callback_data="uz")],
    [InlineKeyboardButton(text="🇷🇺 Russian", callback_data="ru")],
    [InlineKeyboardButton(text="🇬🇧 English", callback_data="en")],
])

telefon_raqam_keyboard = ReplyKeyboardMarkup(
    keyboard=[[KeyboardButton(text="📞 Telefon raqam", request_contact=True)]],
    resize_keyboard=True,
    one_time_keyboard=True
)

test_tanlash_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="1111", callback_data="test_1111"),
     InlineKeyboardButton(text="2222", callback_data="test_2222")],
    [InlineKeyboardButton(text="3333", callback_data="test_3333"),
     InlineKeyboardButton(text="4444", callback_data="test_4444")],
    [InlineKeyboardButton(text="5555", callback_data="test_5555")],
])

user_panel_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="📃 Test boshlash", callback_data="start_test")],
    [InlineKeyboardButton(text="🔎 Testni tekshirish", callback_data="check_test")],
])

amdin_panel_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="👥 Foydalanuvchilar ro'yxati", callback_data="user_list")],
    [InlineKeyboardButton(text="📊 Statistika", callback_data="statistics")],
    [InlineKeyboardButton(text="🧾 Testlar", callback_data="tests")],
    [InlineKeyboardButton(text="🆕 Test qo'shish", callback_data="add_test")],
])

# optional: admin quick test list
admin_tests_keyboard = InlineKeyboardMarkup(inline_keyboard=[
    [InlineKeyboardButton(text="1111", callback_data="admin_test_1111"),
     InlineKeyboardButton(text="2222", callback_data="admin_test_2222")],
    [InlineKeyboardButton(text="3333", callback_data="admin_test_3333"),
     InlineKeyboardButton(text="4444", callback_data="admin_test_4444")],
    [InlineKeyboardButton(text="5555", callback_data="admin_test_5555")],
])