import json
import os

def load_translations(language_code):
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    file_path = os.path.join(base_dir, 'translations', f'{language_code}.json')
    
    if not os.path.exists(file_path):
        file_path = os.path.join(base_dir, 'translations', 'en.json')
        
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)
