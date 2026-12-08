import json
import os

def load_translations(language_code):
    """Loads the translation JSON file for the given language code."""
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    file_path = os.path.join(base_dir, 'translations', f'{language_code}.json')
    
    # Fallback to English if file doesn't exist
    if not os.path.exists(file_path):
        file_path = os.path.join(base_dir, 'translations', 'en.json')
        
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)