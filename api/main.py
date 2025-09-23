from fastapi import FastAPI, Request
from fastapi import FastAPI, Request, Body, HTTPException
from fastapi.responses import JSONResponse
import os
import json
import traceback
import re

from pydantic import BaseModel, Field
from typing import List, Optional, Any, Dict, Union

# Создаем директории, если они не существуют
project_root = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
for dir_name in ["data", "logs"]:
    dir_path = os.path.join(project_root, dir_name)
    if not os.path.exists(dir_path):
        os.makedirs(dir_path)

# Функция для очистки текста, аналогичная той, что используется в GUI
# Копируем эту логику, чтобы API и GUI работали одинаково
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

class Message(BaseModel):
    id: int
    type: str
    date: str
    from_: Optional[str] = Field(None, alias="from")
    text: Optional[Any] = None
    reactions: Optional[Any] = None
    photo: Optional[Any] = None
    poll: Optional[Any] = None

class InputData(BaseModel):
    name: str
    type: str
    id: int
    messages: List[Message]
    filter_type: Optional[str] = None
    filter_text: Optional[str] = None
    filter_author: Optional[str] = None
    filter_date_from: Optional[str] = None
    filter_date_to: Optional[str] = None
    only_text: Optional[bool] = False
    clean_params: Optional[Dict[str, bool]] = None
    exclude_fields: Optional[List[str]] = None

class OutputData(BaseModel):
    result: str
    messages: List[Dict[str, Any]]
    file: str

app = FastAPI(title="TG_clear API", description="API для фильтрации Telegram JSON. Все параметры и ответы — на русском языке.")

@app.post("/process", response_model=OutputData, summary="Фильтрация Telegram JSON", response_description="Отфильтрованный массив сообщений и путь к файлу")
async def process_json(
    data: InputData = Body(..., example={
        "name": "ОШИБКА ВЫЖИВШЕГО Chat",
        "type": "private_supergroup",
        "id": 123,
        "messages": [
            {"id": 1, "type": "message", "date": "2024-01-01", "from": "A", "text": "Привет"},
            {"id": 2, "type": "service", "date": "2024-01-02", "from": "B", "text": ""}
        ],
        "filter_type": "message",
        "filter_text": "Привет",
        "filter_author": "A",
        "only_text": True,
        "clean_params": {"clean_newlines": True, "clean_spaces": True}
    })
):
    try:
        # Получаем данные из запроса
        name = data.name
        filter_type = data.filter_type
        filter_text = data.filter_text
        filter_author = data.filter_author
        only_text = data.only_text
        clean_params = data.clean_params or {}
        
        # Преобразуем Pydantic модели в словари для обработки
        messages = [msg.dict(by_alias=True) for msg in data.messages]

        # Глубокая очистка текста (аналогично GUI)
        filtered = []
        for msg in messages:
            if 'text' in msg:
                msg['text'] = clean_text(msg['text'], clean_params)
            # Удалить сообщения с пустым текстом по умолчанию, как в GUI
            remove_empty = clean_params.get('remove_empty_text', True)  # По умолчанию True
            if remove_empty and ('text' in msg) and (not msg['text'] or (isinstance(msg['text'], str) and not msg['text'].strip())):
                continue
            filtered.append(msg)
        messages = filtered

        # Применение фильтров (аналогично GUI)
        def message_passes(msg):
            if filter_type and msg.get("type") != filter_type:
                return False
            if filter_text:
                text = msg.get("text", "")
                if isinstance(text, list):
                    text = " ".join([t if isinstance(t, str) else t.get("text", "") for t in text])
                if filter_text.lower() not in str(text).lower():
                    return False
            if filter_author and msg.get("from") != filter_author:
                return False
            if only_text and (msg.get("text", "") == "" or msg.get("text", []) == []):
                return False
            return True

        # Применяем дополнительные функции очистки (аналогично GUI)
        # Создаем регулярное выражение для поиска эмодзи
        import re
        emoji_pattern = re.compile(
            "[\U0001F600-\U0001F64F"  # emoticons
            "\U0001F300-\U0001F5FF"  # symbols & pictographs
            "\U0001F680-\U0001F6FF"  # transport & map symbols
            "\U0001F1E0-\U0001F1FF"  # flags
            "\U00002700-\U000027BF"  # dingbats
            "\U0001F900-\U0001F9FF"  # supplemental symbols and pictographs
            "\U00002600-\U000026FF"  # miscellaneous symbols
            "]+", flags=re.UNICODE)

        # Финальная фильтрация
        filtered_messages = []
        for msg in messages:
            if message_passes(msg):
                # Удалить сообщения только с эмодзи
                if clean_params.get('remove_emoji_only'):
                    text = msg.get('text', '')
                    if isinstance(text, str) and emoji_pattern.fullmatch(text.strip()):
                        continue
                    if isinstance(text, list):
                        joined = ''.join([t if isinstance(t, str) else t.get('text', '') for t in text])
                        if emoji_pattern.fullmatch(joined.strip()):
                            continue
                # Удалить все эмодзи из текста
                if clean_params.get('remove_emoji_text'):
                    text = msg.get('text', '')
                    if isinstance(text, str):
                        msg['text'] = emoji_pattern.sub('', text)
                    elif isinstance(text, list):
                        msg['text'] = [emoji_pattern.sub('', t) if isinstance(t, str) else t for t in text]
                # Удалить разметку bold/italic/emoji
                if clean_params.get('remove_entities_format'):
                    for ent_field in ['entities', 'text_entities']:
                        if ent_field in msg and isinstance(msg[ent_field], list):
                            msg[ent_field] = [e for e in msg[ent_field] if e.get('type') not in ['bold', 'italic', 'underline', 'strikethrough', 'code', 'pre', 'emoji']]
                filtered_messages.append(msg)

        # Удаляем указанные поля из сообщений
        exclude_keys = data.exclude_fields or []
        # Игнорируем ключи, которые относятся к другим функциям очистки
        ignore_keys = ['remove_emoji_text','remove_emoji_only','remove_entities_format','remove_markup']
        exclude_keys = [k for k in exclude_keys if k not in ignore_keys]
        
        # Применяем удаление разметки из текста (если это список)
        remove_markup = clean_params.get('remove_markup', False)
        for msg in filtered_messages:
            # Удаляем выбранные поля
            for key in exclude_keys:
                if key in msg:
                    del msg[key]
            # Фильтрация массива text: удаление служебных типов
            if remove_markup and isinstance(msg.get('text', None), list):
                msg['text'] = [
                    t for t in msg['text']
                    if (isinstance(t, str) or (
                        isinstance(t, dict) and t.get('type', '') not in [
                            'bold', 'italic', 'underline', 'strikethrough', 'code', 'pre', 'emoji', 'hashtag'
                        ]
                    ))
                ]

        # Формируем результат
        result = {
            "name": name,
            "type": data.type,
            "id": data.id,
            "messages": filtered_messages
        }

        # Сохраняем результат в файл - используем абсолютный путь к корневой папке проекта
        project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
        data_dir = os.path.join(project_root, "data")
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)
        file_path = os.path.join(data_dir, f"{name}.json")
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)

        return OutputData(result="ok", messages=filtered_messages, file=file_path)
    except Exception as e:
        # Логируем ошибку - используем абсолютный путь
        project_root = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
        logs_dir = os.path.join(project_root, "logs")
        if not os.path.exists(logs_dir):
            os.makedirs(logs_dir)
        error_log_path = os.path.join(logs_dir, "error.log")
        with open(error_log_path, "a", encoding="utf-8") as log:
            log.write(traceback.format_exc() + "\n")
        raise HTTPException(status_code=500, detail=str(e))
