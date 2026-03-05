from aiogram.fsm.state import StatesGroup, State

class User(StatesGroup):
    username = State()
    FIO = State()
    phone_number = State()
    education = State()
    birth_date = State()
    achivments = State()
    email = State()
    websites = State()