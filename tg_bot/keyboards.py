from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

keyboard_1 = ReplyKeyboardMarkup(keyboard=[
    [KeyboardButton(text="Мой Профиль")], 
    # вывод данных профиля, можно поменять данные
    # можно посмотреть статистику
    # можно посмотреть тарифы (я хуй знает)
    #  
    [KeyboardButton(text="Мои Резюме")],
    # добавить резюме
    # сгенерировать пдф
    # посмтреть все пдф
    # ну и еще че-нить можно
    #
    [KeyboardButton(text="Просмотр вакансий")],
    # Просмотр вакансий
    # hh
    # linkedin
    # стажировки (актуальная информация по ним)
    #
    [KeyboardButton(text="Помочь с вопросами")]
    # решить тестовое
    # сгенерировать текст на основе резюме
    # 

], resize_keyboard=True
)

keyboard_cv = ReplyKeyboardMarkup(keyboard=[
    [KeyboardButton(text="Назад"), KeyboardButton(text="Добавить Резюме")]
], resize_keyboard=True
)

cv_types = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="Сгенерировать PDF", 
                              callback_data="PDF"),
        InlineKeyboardButton(text="Редактировать Резюме", 
                            callback_data="edit")]
    ]
)


