import pathlib
import sys
from rendercv.schema import sample_generator
import subprocess
import re
from pathlib import Path
import asyncio
import os
import aiofiles

class CV_PDF:

    def clean_yaml_wrapper(raw_yaml: str) -> str:
        lines = raw_yaml.splitlines()
        
        if lines and lines[0].strip().startswith('```'):
            lines = lines[1:]
       
        if lines and lines[-1].strip().startswith('```'):
            lines = lines[:-1]
        return '\n'.join(lines)

    async def update_cv_in_yaml(yaml_file_path, new_cv_string):
        cleaned_cv = CV_PDF.clean_yaml_wrapper(new_cv_string)
        
        async with aiofiles.open(yaml_file_path, 'r', encoding='utf-8') as file:
            content = await file.read()
        
        pattern = r'(cv:.*?)(?=\n\w+:|$)'
        new_content = re.sub(pattern, cleaned_cv, content, flags=re.DOTALL)
        
        async with aiofiles.open(yaml_file_path, 'w', encoding='utf-8') as file:
            await file.write(new_content)
        
        print(f"Файл {yaml_file_path} успешно обновлен!")
        return True


    @staticmethod
    async def generate_my_cv(yaml_filename):
        
        output_dir = "rendercv_output"
        
        my_env = os.environ.copy()
        my_env["PYTHONIOENCODING"] = "utf-8"

        try:
            result = subprocess.run(
                [sys.executable, "-m", "rendercv", "render", yaml_filename],
                capture_output=True,
                text=True,
                check=True,
                encoding='utf-8',
                env=my_env
            )
            print("Команда rendercv выполнена успешно.")
            
        except subprocess.CalledProcessError as e:
            
            print(f"RenderCV вернул ошибку:")
            print(e.stderr[:500] if e.stderr else "Нет описания ошибки")
        except Exception as e:
            print(f"Критическая ошибка запуска: {e}")
            return None

        
        possible_dirs = [
            output_dir,                   
            os.path.join("pdf", output_dir), 
            os.path.dirname(yaml_filename) 
        ]

        pdf_files = []
        for directory in possible_dirs:
            if os.path.exists(directory):
                for root, dirs, files in os.walk(directory):
                    for file in files:
                        if file.endswith(".pdf"):
                            full_path = os.path.join(root, file)
                            pdf_files.append(full_path)
        
        if pdf_files:
            latest_file = max(pdf_files, key=os.path.getctime)
            print(f"Найден PDF файл: {latest_file}")
            return latest_file
        
        print("PDF файл не найден ни в одной из папок.")
        return None


    @staticmethod
    async def generate_pdf_bytes(cv: str):
        
        yaml_file = "pdf/Мое_Резюме_CV.yaml"
        
        try:
            await CV_PDF.update_cv_in_yaml(yaml_file, cv)
            
            pdf_path = await CV_PDF.generate_my_cv(yaml_file)
            
            if pdf_path and os.path.exists(pdf_path):
                async with aiofiles.open(pdf_path, 'rb') as f:
                    pdf_bytes = await f.read()
                
                try:
                    os.remove(pdf_path)
                    print(f"Временный файл {pdf_path} удален.")
                except OSError as e:
                    print(f"Не удалось удалить файл: {e}")
                
                return pdf_bytes
            else:
                print("Файл не был создан.")
                return None
                
        except Exception as e:
            print(f"Произошла ошибка в generate_pdf_bytes: {e}")
            return None

        
#asyncio.run(CV_PDF.generate_my_cv("pdf/Мое_Резюме_CV.yaml"))

'''
yaml_content = sample_generator.create_sample_yaml_input_file(
    file_path=pathlib.Path("ту.yaml"),
    name="Петр Петров",
    theme="engineeringclassic",  
    locale="russian"  
)
print(f"YAML-файл создан")
'''

    




