import re

import re

# Функция для очистки текста сообщения
# Принимает текст и словарь с настройками очистки
# Возвращает очищенный текст
def clean_text(text, clean_params):
    # Объединить массив текста
    if clean_params.get('join_text_array', True) and isinstance(text, list):
        text = ' '.join(str(t) for t in text)
    # Удалить переносы строк
    if clean_params.get('clean_newlines', False) and isinstance(text, str):
        text = text.replace('\n', ' ').replace('\r', ' ')
    # Удалить лишние пробелы и табуляции
    if clean_params.get('clean_spaces', False) and isinstance(text, str):
        text = re.sub(r'[ \t]+', ' ', text)
    # Удалить невидимые символы
    if clean_params.get('clean_invisible', False) and isinstance(text, str):
        text = re.sub(r'[\u200b\u2060\ufeff]', '', text)
    # Удалить HTML/Markdown-теги
    if clean_params.get('remove_html_md', False) and isinstance(text, str):
        text = re.sub(r'<[^>]+>', '', text)  # HTML
        text = re.sub(r'\*\*|__|~~|`|\[.*?\]\(.*?\)', '', text)  # Markdown
    # Удалить лишние пробелы после всех этапов
    if isinstance(text, str):
        text = text.strip()
    return text
