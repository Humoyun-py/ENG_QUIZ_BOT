from aiogram.fsm.state import State, StatesGroup

class RegistrationStates(StatesGroup):
    til_tanlash = State()
    ism = State()
    familiya = State()
    yosh = State()
    telefon_raqam = State()


class TestStates(StatesGroup):
    test_tanlash = State()
    javob_berish = State()
    natija_korish = State()