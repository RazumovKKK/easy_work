import aiohttp
import asyncio
import aiofiles
from typing import List, Optional
from datetime import datetime
import locale
import json

class Parse_HH:

    def сonvert_date(date_str: str, include_time: bool = True) -> str:
        dt = datetime.fromisoformat(date_str)
        try:
            locale.setlocale(locale.LC_TIME, 'UTF-8')
            if include_time:
                return dt.strftime("%d %B %Y, %H:%M")
            else:
                return dt.strftime("%d %B %Y")
        except locale.Error:
            months = {
                1: 'января', 2: 'февраля', 3: 'марта', 4: 'апреля',
                5: 'мая', 6: 'июня', 7: 'июля', 8: 'августа',
                9: 'сентября', 10: 'октября', 11: 'ноября', 12: 'декабря'
            }
            day = dt.day
            month = months[dt.month]
            year = dt.year
            if include_time:
                return f"{day} {month} {year}, {dt.hour:02d}:{dt.minute:02d}"
            else:
                return f"{day} {month} {year}"

    def convert_salary(salary):
        if (salary == None): return "Не указана"
        elif (salary.get("from") != None and salary.get("to") != None):
            return str(salary.get("from")) + "-" + str(salary.get("to"))
        elif (salary.get("from") == None and salary.get("to") != None):
            return "до " + str(salary.get("to"))
        elif (salary.get("from") != None and salary.get("to") == None):
            return "от " + str(salary.get("from"))
        
    def convert_exp(exp):
        if (exp == None): return "Опыт не требуется"
        else: return exp.get("name")

    def compile_vacancies(datas) -> List[dict]:

        vacancies = datas.get("items", [])
        compiled_data = []
        i = 1
        for data in vacancies:
            data_compile = {
                "id": data.get("id"),
                "name": data.get("name"), 
                "area": data.get("area", {}).get("name"),
                "salary": Parse_HH.convert_salary(data.get("salary")),
                "published_at": Parse_HH.сonvert_date(data.get("published_at")),
                "vacancy_url":data.get("alternate_url"),
                "apply_job_url":data.get("apply_alternate_url"),
                "company": data.get("employer", {}).get("name"),
                "experience": Parse_HH.convert_exp(data.get("experience"))
            }
                
            compiled_data.append(data_compile)
            i+= 1
        return compiled_data
    
    def convert_description_vac(data) -> dict:

        description = data.get("description")
        skills = [skill.get('name') for skill in data.get('key_skills', [])]
        compiled_data = {
            "description": description,
            "key_skills": skills
        }
        
        return compiled_data
    
    def convert_description_vac_str(data) -> str:
        description = data.get("description")
        skills = [skill.get('name') for skill in data.get('key_skills', [])]
        skill_str = ""
        for skill in skills:
            skill_str += skill
        output = "Описание вакансии: " + description + "\nКлючевые навыки: " + skill_str
        return output
        
        
            
    @staticmethod
    async def get_regions():
        async with aiohttp.ClientSession() as session:
            async with session.get("https://api.hh.ru/areas") as resp:
                data = await resp.json()
                return data
            
    @staticmethod
    async def find_city_id(name: str) -> int:
        if name == "none":
            return 0

        async with aiofiles.open('hh/regions.json', 'r', encoding='utf-8') as f:
            content = await f.read()
        data = json.loads(content)

        city_name = name
        matches = Parse_HH.find_city_by_name(data, city_name)

        if not matches:
            return 0
        else:
            city_id, full_path = matches[0]
            return city_id

    @staticmethod
    def find_city_by_name(items, target_name: str, path: str = ""):
        results = []
        for item in items:
            current_name = item['name']
            current_path = f"{path} / {current_name}" if path else current_name

            if target_name.lower() in current_name.lower():
                results.append((item['id'], current_path))

            if item.get('areas'):
                results.extend(Parse_HH.find_city_by_name(item['areas'], target_name, current_path))
        return results
    
    @staticmethod
    async def hh_api(params: dict) -> List[dict]:
        async with aiohttp.ClientSession() as session:
            async with session.get("https://api.hh.ru/vacancies", params=params) as resp:
                data = await resp.json()
                compiled_data = Parse_HH.compile_vacancies(data)
                return compiled_data

    @staticmethod
    async def get_new_vacancies(skill_name: str) -> List[dict]:
        
        params = {'page': 1, 'per_page': 5, 'text': "!" + skill_name}
        return await Parse_HH.hh_api(params)
         
    @staticmethod
    async def get_new_vacancies_by_area(skill_name: str, area: str) -> List[dict]:
        area_id = await Parse_HH.find_city_id(area)
        if (area_id != 0): params = {'page': 1, 'per_page': 5, 'text': "!" + skill_name, 'area': area_id}
        else: params = {'page': 1, 'per_page': 5, 'text': "!" + skill_name}
        return await Parse_HH.hh_api(params)
    
    @staticmethod
    async def get_more_inf_about_vac(vac_id: int) -> str:
         async with aiohttp.ClientSession() as session:
            async with session.get(f"https://api.hh.ru/vacancies/{vac_id}") as resp:
                data = await resp.json()
                compiled_data = Parse_HH.convert_description_vac_str(data)
                return compiled_data

