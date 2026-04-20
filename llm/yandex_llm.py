import os
import asyncio
from openai import AsyncOpenAI
from dotenv import load_dotenv

load_dotenv()

YANDEX_CLOUD_FOLDER = os.getenv("YANDEX_FOLDER")
YANDEX_CLOUD_API_KEY = os.getenv("YANDEX_API_KEY")
YANDEX_CLOUD_MODEL = "yandexgpt/rc"

class Yandex_LLM:

    client = AsyncOpenAI(
        api_key=YANDEX_CLOUD_API_KEY,
        base_url="https://ai.api.cloud.yandex.net/v1",
        project=YANDEX_CLOUD_FOLDER
    )

    @staticmethod
    async def generate_ans(prompt: str):
        response = await Yandex_LLM.client.responses.create(
            model=f"gpt://{YANDEX_CLOUD_FOLDER}/{YANDEX_CLOUD_MODEL}",
            temperature=0.3,
            instructions=(r"""
Помоги пользователю решить поставленную задачу
"""),
            input=prompt,
            max_output_tokens=500
        )
        return response.output_text
        

    @staticmethod
    async def generate_cover_letter(user_info: str, vac_info: str):
        response = await Yandex_LLM.client.responses.create(
            model=f"gpt://{YANDEX_CLOUD_FOLDER}/{YANDEX_CLOUD_MODEL}",
            temperature=0.3,
            instructions=(r"""
Ты профессионал в том, чтобы устраиваться на работу
Тебе надо помочь пользователю написать сопроводительное письмо, основываясь на его данных и на данных вакансии
Сопроводительное письмо должно быть небольшим (не больше 1000 символов)
Тебе надо сделать его таким, чтобы работодатель захотел взять пользователя на работу
Это не официальное письмо, можно не указывать контактные данные
Напиши почему именно пользователь идеально подходит на вакансию
"""),
            input="Информация обо мне: " + user_info + "\nИнформация по вакансии: " + vac_info,
            max_output_tokens=500
        )
        return response.output_text
    


    @staticmethod
    async def chat_coach(history: list[dict]):
        """
        history — список сообщений вида [{"role": "user"|"assistant", "content": "..."}]
        Возвращает ответ ассистента строкой.
        """
        response = await Yandex_LLM.client.responses.create(
            model=f"gpt://{YANDEX_CLOUD_FOLDER}/{YANDEX_CLOUD_MODEL}",
            temperature=0.5,
            instructions=(
                "Ты профессиональный карьерный коуч по поиску работы для молодых специалистов. "
                "Помогаешь пользователю улучшить его навыки, отвечая на его вопросы. "
                "Говори дружелюбно, по делу, без воды. Если уместно — задавай уточняющие "
                "вопросы и давай конкретные практические советы. Отвечай на русском языке. "
                "Не придумывай факты о пользователе, если он их не сообщил."
            ),
            input=history,
            max_output_tokens=600,
        )
        return response.output_text
        

    @staticmethod
    async def generate_cv_yaml(prompt: str):

        response = await Yandex_LLM.client.responses.create(
            model=f"gpt://{YANDEX_CLOUD_FOLDER}/{YANDEX_CLOUD_MODEL}",
            temperature=0.3,
            instructions=(
            r"""
            Ты профессиональный HR. 
            Твоя задача написать Yaml файл для библиотеки rendercv, которая генерирует резюме, на основе информации, которую тебе даст пользователь
            Также напиши небольшое описание пользователя (как будто он пишет это от своего имени) как специалиста и вставь это в шаблон
            Если у пользователя нет каких-то ячеек, то оставь их пустыми, либо удали их
вот шаблон:
cv:
  name: John Doe
  location: San Francisco, CA
  email: john.doe@email.com
  phone: "+79177019504"
  social_networks:
    - network: LinkedIn
      username: rendercv
    - network: GitHub
      username: rendercv
  sections:
    О себе:
      - 
    Навыки:
      -
    Опыт:
      -
    Образование:
      - institution: Princeton University
        area: Computer Science, bachelor
        start_date: 2018-09
        end_date: 2023-05
        location: Princeton, NJ
        summary: ""
    Достижения:
      -

В раздел О себе: сгенерируй текст, который описывает пользователя
В раздел Опыт: добавляй информацию о его реализованных проектах
В раздел Достижения: добавь информацию о достижениях пользователя
В разделе Навыки: если получится, то группируй как-нибудь данные
Например, на вход PostgreSQL, SQL, Java, Приготовление пельменей. Ответ:
Навыки:
  - 1)Базы данных -
    PostgreSQL, SQL
    
  - 2)Языки программирования -
    Java
  - 3) Другое (кулинария) -
    Приготовление пельменей

Также по возможности добавляй в описания Опыта, Достижений что-то от себя, чтобы они выглядили более профессионально

Важно! не оставляй какой-либо из раздела в Sections пустыми! 
НЕЛЬЗЯ ЧТОБЫ БЫЛО
Навыки:
  -
Можно
Навыки:
  - Нету навыков
Нельзя
Опыт:
  -
Можно
Опыт:
  - Не было комерческого опыта работы

НЕЛЬЗЯ
social_networks:
    - network: 
      username: 

МОЖНО
social_networks:
            """),
            input=prompt,
            max_output_tokens=500
        )
        return response.output_text
    
