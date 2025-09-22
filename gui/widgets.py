EXCLUDE_FIELDS = {
    'file_name': 'Исключить file_name (имя файла)',
    'file_size': 'Исключить file_size (размер файла)',
    'thumbnail': 'Исключить thumbnail (превью)',
    'thumbnail_file_size': 'Исключить thumbnail_file_size (размер превью)',
    'mime_type': 'Исключить mime_type (тип файла)',
    'duration_seconds': 'Исключить duration_seconds (длительность медиа)',
    'date_unixtime': 'Исключить date_unixtime (дата в unixtime)',
    'edited': 'Исключить edited (дата редактирования)',
    'edited_unixtime': 'Исключить edited_unixtime (редактирование unixtime)',
    'from_id': 'Исключить from_id (ID автора)',
    'forwarded_from': 'Исключить forwarded_from (от кого переслано)',
    'saved_from': 'Исключить saved_from (откуда сохранено)',
    'photo_file_size': 'Исключить photo_file_size (размер фото)',
    'width': 'Исключить width (ширина медиа)',
    'height': 'Исключить height (высота медиа)',
    'text_entities': 'Исключить text_entities (разметка текста)',
    'reply_to_message_id': 'Исключить reply_to_message_id (ответ на сообщение)',
    'link': 'Исключить link (ссылки)',
    'reactions': 'Исключить reactions (реакции, эмодзи)',
    'photo': 'Исключить photo (фото, изображения)',
    'poll': 'Исключить poll (опросы)',
    'attachments': 'Исключить attachments (вложения)',
    'forward': 'Исключить forward (пересланные сообщения)',
    'reply': 'Исключить reply (ответы)',
    'entities': 'Исключить entities (разметка текста)',
    'views': 'Исключить views (просмотры)',
    'edit_date': 'Исключить edit_date (дата редактирования)',
    'reply_markup': 'Исключить reply_markup (кнопки, inline)',
    'media_type': 'Исключить media_type (тип медиа)',
    'file': 'Исключить file (файлы)',
    'audio': 'Исключить audio (аудио)',
    'video': 'Исключить video (видео)',
    'voice': 'Исключить voice (голосовые сообщения)',
    'sticker': 'Исключить sticker (стикеры)',
    'contact': 'Исключить contact (контакты)',
    'location': 'Исключить location (геолокация)',
    'via_bot': 'Исключить via_bot (бот, через которого отправлено)',
    'grouped_id': 'Исключить grouped_id (группировка медиа)',
    'scheduled': 'Исключить scheduled (запланированные сообщения)',
    'webpage': 'Исключить webpage (веб-страницы, предпросмотр)',
    'invoice': 'Исключить invoice (счета, платежи)',
    'payment': 'Исключить payment (информация о платеже)',
    'gif': 'Исключить gif (анимированные изображения)',
    'animation': 'Исключить animation (анимация)',
    'game_score': 'Исключить game_score (очки в игре)',
    'photo_size': 'Исключить photo_size (размер фото)',
    'document': 'Исключить document (документы)',
    'caption': 'Исключить caption (подписи к медиа)',
    'url': 'Исключить url (ссылки)',
    'type': 'Исключить type (тип сообщения)',
    'remove_emoji_text': 'Удалить все эмодзи из текста',
    'remove_emoji_only': 'Удалять сообщения только с эмодзи',
    'remove_entities_format': 'Удалить разметку bold/italic/emoji',
    'remove_markup': 'Удалять разметку (bold, italic, hashtag и др.)',
    'mention': 'Исключить mention (@...)',
    'remove_invisible': 'Удалять невидимые/пустые сообщения',
}

DEEP_CLEAN_CATEGORIES = [
    ('Удаление переносов', [
        ('clean_newlines', 'Удалить все переносы строк (\n, \r) из текста', 'Удаляет все символы \n и \r из текста сообщений.')
    ]),
    ('Удаление пробелов', [
        ('clean_spaces', 'Удалить лишние пробелы и табуляции из текста', 'Удаляет лишние пробелы и табуляции, приводит текст к компактному виду.')
    ]),
    ('Удаление невидимых символов', [
        ('clean_invisible', 'Удалить невидимые символы (например, \u200b, \u2060, \ufeff)', 'Удаляет невидимые символы, которые могут мешать анализу текста.')
    ]),
    ('Обработка структуры текста', [
        ('join_text_array', 'Объединить массив текста в одну строку', 'Если текст представлен как массив, объединяет его в одну строку.')
    ]),
    ('Удаление пустого текста', [
        ('remove_empty_text', 'Удалить сообщения с пустым текстом', 'Удаляет сообщения, в которых после очистки текст полностью отсутствует.')
    ]),
    ('Удаление HTML/Markdown', [
        ('remove_html_md', 'Удалить HTML/Markdown-теги из текста', 'Удаляет все HTML и Markdown-теги из текста сообщений.')
    ]),
]
