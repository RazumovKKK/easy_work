import re
import json

class ConvertData:

    @staticmethod
    def convert_websites(text: str) -> dict[str, str]:
        pattern = r'(\w+)\s*-\s*(\S+)'
        matches = re.findall(pattern, text)
        return dict(matches)
    
    @staticmethod
    def get_cv_id(text: str) -> str:
        for line in text.split('\n'):
            if 'CV_ID:' in line:
                cv_id = line.split('CV_ID:')[1].strip()
                return cv_id
        return None
    