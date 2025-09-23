import os
import sys
import os

# добавляем корневой каталог проекта в sys.path
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, project_root)

import json
import requests
from PyQt5.QtCore import QCoreApplication, QSettings
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QFileDialog, QLabel, QComboBox, QCheckBox, QLineEdit, QScrollArea, QGroupBox
from gui.dialogs import StopWordsEditor, SpecialCharsEditor
# Теперь можно импортировать модули из пакета gui
from gui.widgets import EXCLUDE_FIELDS, DEEP_CLEAN_CATEGORIES
from gui.dialogs import StopWordsEditor, SpecialCharsEditor
from core.cleaner import clean_text

# Настройка пути к Qt плагинам
qt_platforms_path = r'C:\Users\пользователь\AppData\Roaming\Python\Python311\site-packages\qt5_applications\Qt\plugins\platforms'
if os.path.exists(qt_platforms_path):
    os.environ['QT_QPA_PLATFORM_PLUGIN_PATH'] = qt_platforms_path
    print(f'Установлен путь к Qt плагинам: {qt_platforms_path}')
else:
    print(f'Путь к Qt плагинам не найден: {qt_platforms_path}')
class TGClearGUI(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('TG_clear — фильтрация Telegram JSON')
        self.layout = QVBoxLayout()
        self.label = QLabel('Выберите JSON-файл Telegram')
        self.layout.addWidget(self.label)
        self.btn_file = QPushButton('Выбрать файл')
        self.btn_file.clicked.connect(self.choose_file)
        self.layout.addWidget(self.btn_file)

        # Фильтры
        self.filter_type = QComboBox()
        self.filter_type.addItems(['message', 'service', 'all'])
        self.layout.addWidget(QLabel('Тип сообщения'))
        self.layout.addWidget(self.filter_type)

        self.filter_text_checkbox = QCheckBox('Только с текстом')
        self.layout.addWidget(self.filter_text_checkbox)

        self.filter_author = QLineEdit()
        self.layout.addWidget(QLabel('Автор (from)'))
        self.layout.addWidget(self.filter_author)

        self.filter_keywords = QLineEdit()
        self.layout.addWidget(QLabel('Ключевые слова'))
        self.layout.addWidget(self.filter_keywords)

                # Инициализация полей для исключения
        self.exclude_fields = {}
        self.deep_clean_categories = DEEP_CLEAN_CATEGORIES
        
        # Вызов метода для настройки чекбоксов
        self.setup_exclude_fields()
        
    def setup_exclude_fields(self):
        """Создает чекбоксы для исключения полей"""
        # Группа для основных опций
        main_group = QGroupBox("Основные опции фильтрации")
        main_layout = QVBoxLayout()
        
        # Панель с кнопками для редактирования списков
        lists_edit_layout = QHBoxLayout()
        
        # Кнопка для редактирования стоп-слов
        edit_stop_words_btn = QPushButton("Редактировать стоп-слова")
        edit_stop_words_btn.clicked.connect(self.edit_stop_words)
        lists_edit_layout.addWidget(edit_stop_words_btn)
        
        # Кнопка для редактирования спецсимволов
        edit_special_chars_btn = QPushButton("Редактировать спецсимволы")
        edit_special_chars_btn.clicked.connect(self.edit_special_chars)
        lists_edit_layout.addWidget(edit_special_chars_btn)
        
        main_layout.addLayout(lists_edit_layout)
        self.layout.addWidget(main_group)
        
        # Чекбоксы для исключения параметров (из widgets.py)
        for k, v in EXCLUDE_FIELDS.items():
            self.exclude_fields[k] = QCheckBox(v)
        


        self.layout.addWidget(QLabel('Поля для исключения из результата:'))
        # Создаем интерфейс только один раз
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        # Сначала стандартные чекбоксы
        for k, cb in self.exclude_fields.items():
            scroll_layout.addWidget(cb)
        # Затем категории глубокой очистки
        for cat_name, items in self.deep_clean_categories:
            scroll_layout.addWidget(QLabel(f'<b>{cat_name}</b>'))
            for key, text, tip in items:
                cb = QCheckBox(text)
                cb.setToolTip(tip)
                self.exclude_fields[key] = cb
                scroll_layout.addWidget(cb)
        scroll_area.setWidget(scroll_content)
        self.layout.addWidget(scroll_area)

        # Кнопки для сохранения/загрузки настроек
        self.btn_save_settings = QPushButton('Сохранить настройки исключения')
        self.btn_save_settings.clicked.connect(self.save_settings)
        self.layout.addWidget(self.btn_save_settings)
        self.btn_load_settings = QPushButton('Загрузить настройки исключения')
        self.btn_load_settings.clicked.connect(self.load_settings_from_json)
        self.layout.addWidget(self.btn_load_settings)
        
        # Кнопки для редактирования стоп-слов и спецсимволов
        self.btn_edit_stop_words = QPushButton('Редактировать стоп-слова')
        self.btn_edit_stop_words.clicked.connect(self.edit_stop_words)
        self.layout.addWidget(self.btn_edit_stop_words)
        
        self.btn_edit_special_chars = QPushButton('Редактировать спецсимволы')
        self.btn_edit_special_chars.clicked.connect(self.edit_special_chars)
        self.layout.addWidget(self.btn_edit_special_chars)

        self.btn_send = QPushButton('Отправить на API')
        self.btn_send.clicked.connect(self.send_to_api)
        self.layout.addWidget(self.btn_send)
        self.btn_offline = QPushButton('Обработать локально (offline)')
        self.btn_offline.clicked.connect(self.process_offline)
        self.layout.addWidget(self.btn_offline)
        self.btn_save = QPushButton('Скачать результат')
        self.btn_save.clicked.connect(self.save_result)
        self.layout.addWidget(self.btn_save)
        self.result_label = QLabel('')
        self.layout.addWidget(self.result_label)
        self.setLayout(self.layout)
        self.file_path = None
        self.last_result_path = None
        
        # Инициализируем пользовательские списки стоп-слов и спецсимволов
        self.user_stop_words = set()
        self.user_special_chars = set()
        
        # Пробуем загрузить настройки
        try:
            self.load_settings()
            self.load_user_settings()
        except Exception as e:
            self.result_label.setText(f'Ошибка при загрузке настроек: {str(e)}')
    
    def load_settings(self):
        """Загружает общие настройки из QSettings"""
        try:
            settings = QSettings('TGClear', 'TGClear')
            
            # Загружаем настройки исключения
            for key, cb in self.exclude_fields.items():
                try:
                    # Пробуем загрузить значение из QSettings
                    value = settings.value(key)
                    if value is not None:
                        cb.setChecked(bool(value))
                except:
                    # Если не удалось загрузить, оставляем значение по умолчанию
                    pass
            
            self.result_label.setText('Настройки загружены')
        except Exception as e:
            self.result_label.setText(f'Ошибка при загрузке настроек: {str(e)}')


    def process_offline(self):
        if not self.file_path:
            self.result_label.setText('Сначала выберите файл!')
            return
        try:
            with open(self.file_path, encoding='utf-8') as f:
                data = json.load(f)
            messages = data.get("messages", [])
            name = data.get("name", "result_offline")
            # Получаем параметры фильтрации из UI
            filter_type = self.filter_type.currentText()
            if filter_type == 'all':
                filter_type = None
            filter_text = self.filter_keywords.text().strip() or None
            filter_author = self.filter_author.text().strip() or None
            only_text = self.filter_text_checkbox.isChecked()

            # Собираем параметры глубокой очистки
            clean_params = {k: cb.isChecked() for k, cb in self.exclude_fields.items()}

            # Глубокая очистка текста
            filtered = []
            for msg in messages:
                if 'text' in msg:
                    # Передаем пользовательские списки стоп-слов и спецсимволов в clean_text
                    msg['text'] = clean_text(msg['text'], clean_params, self.user_stop_words, self.user_special_chars)
                # Удалить сообщения с пустым текстом
                if clean_params.get('remove_empty_text') and ('text' in msg) and (not msg['text'] or (isinstance(msg['text'], str) and not msg['text'].strip())):
                    continue
                filtered.append(msg)
            messages = filtered

            def message_passes(msg):
                if filter_type and msg.get("type") != filter_type:
                    return False
                if filter_text:
                    text = msg.get("text", "")
                    if isinstance(text, list):
                        text = " ".join([t if isinstance(t, str) else t.get("text", "") for t in text])
                    if filter_text.lower() not in text.lower():
                        return False
                if filter_author and msg.get("from") != filter_author:
                    return False
                if only_text and (msg.get("text", "") == "" or msg.get("text", []) == []):
                    return False
                return True

            # Применяем остальные фильтры
            filtered = []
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

            for msg in messages:
                # Исключить сообщения с типом mention
                if self.exclude_fields.get('mention') and self.exclude_fields['mention'].isChecked() and msg.get('type') == 'mention':
                    continue
                # Удалять невидимые/пустые сообщения
                if clean_params.get('remove_invisible'):
                    text = msg.get('text', '')
                    def is_invisible(t):
                        if isinstance(t, str):
                            cleaned = re.sub(r'[\s\u200B\u200C\u200D\uFE0F\uFEFF]', '', t)
                            cleaned = emoji_pattern.sub('', cleaned)
                            return not re.search(r'[a-zA-Zа-яА-Я0-9.,!?;:()"\'\[\]{}<>]', cleaned)
                        return False
                    if isinstance(text, str) and is_invisible(text):
                        continue
                    if isinstance(text, list):
                        joined = ''.join([tt if isinstance(tt, str) else tt.get('text', '') for tt in text])
                        if is_invisible(joined):
                            continue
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
                if message_passes(msg):
                    filtered.append(msg)

            # Исключаем выбранные поля и фильтруем text
            exclude_keys = [k for k, cb in self.exclude_fields.items() if cb.isChecked() and k not in ['remove_emoji_text','remove_emoji_only','remove_entities_format','remove_markup']]
            remove_markup = self.exclude_fields.get('remove_markup', QCheckBox()).isChecked()
            for msg in filtered:
                for key in exclude_keys:
                    if key in msg:
                        del msg[key]
                # Фильтрация массива text: удаление служебных типов
                if remove_markup and isinstance(msg.get('text', None), list):
                    msg['text'] = [
                        t for t in msg['text']
                        if (isinstance(t, str) or (
                            isinstance(t, dict) and t.get('type', '') not in [
                                'bold', 'italic', 'underline', 'strikethrough', 'code', 'pre', 'emoji', 'hashtag', 'link', 'mention'
                            ]
                        ))
                    ]
            result = {
                "name": name,
                "type": data.get("type", "unknown"),
                "id": data.get("id", None),
                "messages": filtered
            }
            # Используем абсолютный путь для сохранения файла
            data_dir = os.path.join(project_root, "data")
            if not os.path.exists(data_dir):
                os.makedirs(data_dir)
            out_path = os.path.join(data_dir, f"{name}_offline.json")
            with open(out_path, "w", encoding="utf-8") as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
            self.last_result_path = out_path
            self.result_label.setText(f'Сообщений после фильтрации: {len(filtered)}\nФайл: {out_path}')
        except Exception as e:
            self.result_label.setText(f'Ошибка: {str(e)}')
    def save_result(self):
        from PyQt5.QtWidgets import QFileDialog
        import shutil
        if not self.last_result_path:
            self.result_label.setText('Нет результата для скачивания!')
            return
        save_path, _ = QFileDialog.getSaveFileName(self, 'Сохранить результат', '', 'JSON Files (*.json)')
        if save_path:
            try:
                shutil.copy(self.last_result_path, save_path)
                self.result_label.setText(f'Результат сохранён: {save_path}')
            except Exception as e:
                self.result_label.setText(f'Ошибка при сохранении: {str(e)}')

    def edit_stop_words(self):
        """Открывает диалоговое окно для редактирования стоп-слов"""
        # Импортируем стандартные стоп-слова из core.cleaner
        from core.cleaner import STOP_WORDS
        
        # Создаем копию объединенного списка стоп-слов (стандартных + пользовательских)
        all_stop_words = STOP_WORDS.copy()
        all_stop_words.update(self.user_stop_words)
        
        # Открываем диалоговое окно
        editor = StopWordsEditor(self, all_stop_words)
        if editor.exec_():
            # Получаем обновленный список стоп-слов
            updated_stop_words = editor.get_stop_words()
            
            # Вычисляем разницу между обновленным списком и стандартным
            self.user_stop_words = updated_stop_words - STOP_WORDS
            
            # Сохраняем пользовательские настройки
            if self.save_user_settings():
                self.result_label.setText('Список стоп-слов обновлен и сохранен')
    
    def edit_special_chars(self):
        """Открывает диалоговое окно для редактирования спецсимволов"""
        # Импортируем регулярное выражение для спецсимволов из core.cleaner
        from core.cleaner import special_char_pattern
        
        # Извлекаем символы из паттерна
        pattern_str = special_char_pattern.pattern
        if pattern_str.startswith('[') and pattern_str.endswith(']'):
            # Убираем квадратные скобки и экранированные символы
            raw_chars = pattern_str[1:-1]
            # Простая очистка от экранированных символов
            standard_chars = set()
            i = 0
            while i < len(raw_chars):
                if raw_chars[i] == '\\' and i + 1 < len(raw_chars):
                    # Это экранированный символ
                    standard_chars.add(raw_chars[i+1])
                    i += 2
                else:
                    standard_chars.add(raw_chars[i])
                    i += 1
        else:
            standard_chars = set()
        
        # Добавляем восклицательный знак, если он отсутствует
        standard_chars.add('!')
        
        # Создаем копию объединенного списка спецсимволов (стандартных + пользовательских)
        all_special_chars = standard_chars.copy()
        all_special_chars.update(self.user_special_chars)
        
        # Открываем диалоговое окно
        editor = SpecialCharsEditor(self, all_special_chars)
        if editor.exec_():
            # Получаем обновленный список спецсимволов
            updated_special_chars = editor.get_special_chars()
            
            # Вычисляем разницу между обновленным списком и стандартным
            self.user_special_chars = updated_special_chars - standard_chars
            
            # Сохраняем пользовательские настройки
            if self.save_user_settings():
                self.result_label.setText('Список спецсимволов обновлен и сохранен')
    
    def save_user_settings(self):
        """Сохраняет пользовательские списки стоп-слов и спецсимволов
        Возвращает True при успешном сохранении, False при ошибке"""
        try:
            settings = QSettings('TGClear', 'TGClear')
            # Сохраняем пользовательские стоп-слова
            stop_words_list = list(self.user_stop_words)
            settings.setValue('user_stop_words', stop_words_list)
            
            # Сохраняем пользовательские спецсимволы
            special_chars_list = list(self.user_special_chars)
            settings.setValue('user_special_chars', special_chars_list)
            
            # Принудительно синхронизируем настройки с диском
            settings.sync()
            return True
        except Exception as e:
            self.result_label.setText(f'Ошибка при сохранении пользовательских настроек: {str(e)}')
            return False
    
    def load_user_settings(self):
        """Загружает пользовательские списки стоп-слов и спецсимволов"""
        try:
            settings = QSettings('TGClear', 'TGClear')
            
            # Загружаем пользовательские стоп-слова
            stop_words_value = settings.value('user_stop_words', [])
            if stop_words_value is not None:
                # Конвертируем список в множество
                self.user_stop_words = set(stop_words_value)
            
            # Загружаем пользовательские спецсимволы
            special_chars_value = settings.value('user_special_chars', [])
            if special_chars_value is not None:
                # Конвертируем список в множество
                self.user_special_chars = set(special_chars_value)
        except Exception as e:
            # В случае ошибки просто используем пустые множества
            self.user_stop_words = set()
            self.user_special_chars = set()
    
    def save_settings(self):
        """Сохраняет общие настройки пользователя"""
        try:
            settings = QSettings('TGClear', 'TGClear')
            
            # Сохраняем настройки из self.exclude_fields
            for key, cb in self.exclude_fields.items():
                try:
                    settings.setValue(key, cb.isChecked())
                except:
                    pass
            
            self.result_label.setText('Настройки сохранены')
        except Exception as e:
            self.result_label.setText(f'Ошибка при сохранении настроек: {str(e)}')
            
    def load_settings_from_json(self):
        """Загружает настройки фильтрации из JSON-файла"""
        try:
            settings_file = os.path.join(os.path.expanduser('~'), '.tg_clear_settings.json')
            if os.path.exists(settings_file):
                with open(settings_file, 'r', encoding='utf-8') as f:
                    settings = json.load(f)
                for k, value in settings.items():
                    if k in self.exclude_fields:
                        self.exclude_fields[k].setChecked(value)
                self.result_label.setText(f'Настройки загружены из {settings_file}')
            else:
                self.result_label.setText('Файл настроек не найден, используется стандартная конфигурация')
        except Exception as e:
            self.result_label.setText(f'Ошибка при загрузке настроек: {str(e)}')
    

            
    def choose_file(self):
        file_path, _ = QFileDialog.getOpenFileName(self, 'Открыть файл', '', 'JSON Files (*.json)')
        if file_path:
            self.file_path = file_path
            self.label.setText(f'Файл выбран: {file_path}')

    def send_to_api(self):
        import requests
        import json
        if not self.file_path:
            self.result_label.setText('Сначала выберите файл!')
            return
        try:
            with open(self.file_path, encoding='utf-8') as f:
                data = json.load(f)
            
            # Получаем параметры фильтрации из UI
            filter_type = self.filter_type.currentText()
            if filter_type == 'all':
                filter_type = None
            filter_text = self.filter_keywords.text().strip() or None
            filter_author = self.filter_author.text().strip() or None
            only_text = self.filter_text_checkbox.isChecked()
            
            # Собираем параметры глубокой очистки
            clean_params = {k: cb.isChecked() for k, cb in self.exclude_fields.items()}
            
            # Формируем данные для отправки на API
            api_data = {
                "name": data.get("name", "result"),
                "type": data.get("type", "private"),
                "id": data.get("id", 0),
                "messages": data.get("messages", []),
                "filter_type": filter_type,
                "filter_text": filter_text,
                "filter_author": filter_author,
                "only_text": only_text,
                "clean_params": clean_params,
                "user_stop_words": list(self.user_stop_words) if self.user_stop_words else [],
                "user_special_chars": list(self.user_special_chars) if self.user_special_chars else []
            }
            
            response = requests.post('http://127.0.0.1:8000/process', json=api_data)
            if response.status_code == 200:
                res = response.json()
                self.last_result_path = res.get("file", "")
                self.result_label.setText(f'Сообщений после фильтрации: {len(res.get("messages", []))}\nФайл: {self.last_result_path}')
            else:
                self.result_label.setText(f'Ошибка: {response.text}')
        except Exception as e:
            self.result_label.setText(f'Ошибка: {str(e)}')

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = TGClearGUI()
    window.show()
    sys.exit(app.exec_())
