import aiohttp
from convert_user_data import ConvertData

class RequestBase:

    _base_url = "http://127.0.0.1:8000"

    async def _get_request(url: str):
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    return data
                else:
                    print(f"Ошибка: {response.status}")
                    return None
                
    async def _post_request(url: str, data: dict):
        async with aiohttp.ClientSession() as session:
            async with session.post(url, json=data) as response:
                print("Статус:", response.status)
                return await response.text()


class UserRequest(RequestBase):

   

    @staticmethod
    async def add_user(data:dict):
        url = UserRequest._base_url + "/add_user"
        output = await UserRequest._post_request(url, data)
        return output
    
    @staticmethod
    async def get_user(user_id: int):
        url = UserRequest._base_url + str(user_id)
        user_inf = await UserRequest._get_request(url)
        return user_inf

    @staticmethod
    async def get_user_by_username(username: str):
        url = UserRequest._base_url + "/users/username/" + username
        user_inf = await UserRequest._get_request(url)
        return user_inf
    
class CVRequest(RequestBase):

    @staticmethod
    async def _get_file_request(url: str):
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as response:
                if response.status == 200:
                    data = await response.read()
                    return data
                else:
                    print(f"Ошибка при скачивании файла: {response.status}")
                    return None

    @staticmethod
    async def get_user_cvs(username: str):
        user = await UserRequest.get_user_by_username(username)
        url = CVRequest._base_url + f"/users/{user["id"]}/cv"
        user_cvs = await CVRequest._get_request(url)
        return user_cvs
    
    @staticmethod
    async def generate_pdf_cv(username: str, cv_id: str):
        user = await UserRequest.get_user_by_username(username)
        url = CVRequest._base_url + f"/users/{user["id"]}/cv/{cv_id}/generate_pdf"
        pdf_bytes = await CVRequest._get_file_request(url)
        return pdf_bytes
        
        

    







                
    



    
        
                
