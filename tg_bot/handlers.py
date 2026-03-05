from aiogram import F, Router
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery, BufferedInputFile
from aiogram.fsm.context import FSMContext
from aiogram.utils.markdown import hbold, hitalic, hlink, hcode, hpre
from fsm_user_models import User
from request_api import UserRequest, CVRequest
from convert_user_data import ConvertData
import keyboards as kb

router = Router()

@router.message(CommandStart())
async def start(message: Message, state: FSMContext):
    await message.reply(f"""Привет, {message.from_user.username}\n
Я профессиональный бот помощник с поиском работы. Со мной ты без лишних нервов и затрат найдешь работу мечты.\n
Вот то, что я умею:

1) Составление резюме
2) Анализ и отслеживание вакансий hh
3) Информация по актуальным стажировкам и отклик на них
4) Выполнение тестовых заданий
5) Помощь со стажировками

Рад быть полезным для Вас!
Для начала работы ответьте на несколько вопросов)

Отвечай честно, ну или как хочешь) На основе твоих ответов я буду помогать тебе с поиском и работы, составлением резюме и других скучных штук
""", reply_markup=kb.keyboard_1)
    await state.set_state(User.FIO)
    await message.answer("Твое ФИО")
    

@router.message(User.FIO)
async def user_phone_number(message:Message, state: FSMContext):
    await state.update_data(FIO=message.text)
    await state.set_state(User.phone_number)
    await message.answer("Твой номер телефона")

@router.message(User.phone_number)
async def user_education(message: Message, state: FSMContext):
    await state.update_data(phone_number=message.text)
    await state.set_state(User.education)
    await message.answer("Хорошо, теперь расскажи мне о твоем образовании. Желательно добавить годы обучения, факультет и все в этом духе)")
    
@router.message(User.education)
async def user_birth_date(message: Message, state: FSMContext):
    await state.update_data(education=message.text)
    await state.set_state(User.birth_date)
    await message.answer("Ой, чуть не забыл, скажи мне когда у тебя день рождения? \nВведи в формате: YYYY-MM-DD\n\nХочу сделать тебе сюрприз в этот день)")

@router.message(User.birth_date)
async def user_achivments(message: Message, state: FSMContext):
    await state.update_data(birth_date=message.text)
    await state.set_state(User.achivments)
    await message.answer("Ну все, жди от меня сюрприза в этот день)\n\nРасскажи о своих достижениях, если их несколько, то каждое достижение пиши с новой строки (но одним сообщениме, так мне будет легче)")

@router.message(User.achivments)
async def user_email(message: Message, state: FSMContext):
    achivments_data = message.text.split("\n")
    await state.update_data(achivments=achivments_data)
    await state.set_state(User.email)
    await message.answer("Мы на финишной прямой! Напиши мне свою электронную почту, чтобы работодатели могли с тобой связаться")

@router.message(User.email)
async def user_websites(message: Message, state: FSMContext):
    await state.update_data(email=message.text)
    await state.set_state(User.websites)
    await message.answer("Последний вопрос, может у тебя есть какие-нибудь ссылки на твои проект, или сайты?\n Напиши их пожалуйста в виде \n GitHub - github_username \nHabr - habr_username")

@router.message(User.websites)
async def user_complete_start_reg(message: Message, state: FSMContext):
    websites_data = ConvertData.convert_websites(message.text)
    await state.update_data(websites=websites_data)
    await state.set_state(User.username)
    await state.update_data(username=message.from_user.username)
    data = await state.get_data()
    await message.answer(f"""
Вот что у нас вышло
                         
📋 Ваши данные:
👤 Username: @{data["username"]}
📝 ФИО: {data["FIO"]}
📞 Телефон: {data["phone_number"]}
🎓 Образование: {data["education"]}
🎂 День рождения: {data["birth_date"]}
🏆 Достижения: {data["achivments"]}
📧 Email: {data["email"]}
🔗 Ссылки: {data["websites"]}
""")
    output = await UserRequest.add_user(data)
    print (data)
    await state.clear()


@router.message(F.text == "Мой Профиль")
async def get_info(message: Message):
    output = await UserRequest.get_user_by_username(message.from_user.username)
    await message.answer(f"""
                         
📋 Ваши данные:
👤 Username: @{output["username"]}
📝 ФИО: {output["FIO"]}
📞 Телефон: {output["phone_number"]}
🎓 Образование: {output["education"]}
🎂 День рождения: {output["birth_date"]}
🏆 Достижения: {output["achivments"]}
📧 Email: {output["email"]}
🔗 Ссылки: {output["websites"]}
""")
    
@router.message(F.text == "Назад")
async def main_menu(message: Message):
    await message.answer("Жду ваших команд",reply_markup=kb.keyboard_1)
    
@router.message(F.text == "Мои Резюме")
async def get_cvs(message: Message):
    user_cvs = await CVRequest.get_user_cvs(message.from_user.username)

    for user_cv in user_cvs:
        skill_str = ""
        experience_str = ""
        for skill in user_cv["skills"]:
            skill_str += skill + " "
        for experience in user_cv["experience"]:
            experience_str += experience + "\n"
        await message.answer(f"""
{hbold(user_cv["name"])}

{hbold("Навыки:")} {skill_str}
{hbold("Опыт:")} {experience_str}
Город: {hitalic(user_cv["city"])}
CV_ID: {user_cv["id"]}
""", parse_mode="HTML", reply_markup=kb.cv_types)
        
@router.callback_query(F.data == "PDF")
async def catalog(callback: CallbackQuery):
    cv_id = ConvertData.get_cv_id(callback.message.text)

    await callback.answer(cv_id + " " + callback.from_user.username)
    status_msg = await callback.message.answer("⏳ Генерирую ваше резюме, подождите...")
    try:
        pdf_bytes = await CVRequest.generate_pdf_cv(
            username=callback.from_user.username, 
            cv_id=cv_id
        )
        
        if pdf_bytes:
            await status_msg.delete()
            file_to_send = BufferedInputFile(
                file=pdf_bytes, 
                filename="My_Resume.pdf"
            )
            
            await callback.message.answer_document(
                document=file_to_send,
                caption="✅ Ваше резюме готово!"
            )
        else:
            await status_msg.edit_text("❌ Не удалось сгенерировать PDF. Попробуйте позже.")
            
    except Exception as e:
        print(f"Ошибка в хэндлере: {e}")
        await status_msg.edit_text("❌ Произошла ошибка при обработке запроса.")
    



