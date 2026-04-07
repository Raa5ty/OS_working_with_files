''' Тема: Практические задания по работе с файлами, операционной системой, путями, кодировками и сериализацией данных в Python.

    Закрепить и углубить знания по работе с файлами, операционной системой, путями, кодировками и сериализацией данных в Python.
    Выполните следующие задания, объединяя все пройденные концепции в одном проекте.
    
### **Задание 1: Управление проектной структурой и файловой системой**


 **1. Создание и управление директориями:**

- Напишите скрипт, который автоматически создаст следующую структуру директорий для вашего проекта:

  ```

  project_root/

    ├── data/

    │   ├── raw/

    │   ├── processed/

    ├── logs/

    ├── backups/

    └── output/

  ```
- Убедитесь, что все директории созданы, и если они уже существуют, не вызывайте ошибку.

2. **Создание и запись данных в файлы:**

- В директории `data/raw/` создайте несколько текстовых файлов с произвольным содержимым на разных языках, используя разные кодировки (русский: UTF-8, английский: ASCII).
- Заполните директорию `logs/` лог-файлом с записями о выполнении предыдущих шагов, включая дату и время создания файлов и директорий.
'''

# Задача 1: Управление проектной структурой и файловой системой
import os
import logging

# Создание структуры директорий
directories = [
    "project_root/data/raw/",
    "project_root/data/processed/",
    "project_root/logs/",
    "project_root/backups/",
    "project_root/output/"
]

for directory in directories:
    os.makedirs(directory, exist_ok=True)

# Настройка логирования с записью в файл app.log в директории logs, в формате {[дата: время: путь к файлу: номер строки: сообщение}
logging.basicConfig(filename='project_root/logs/app.log', level=logging.INFO, format='[%(asctime)s: %(pathname)s: %(lineno)d] %(message)s')
        
# Создание текстовых файлов с разными кодировками
data_raw_dir = os.path.join('project_root', 'data', 'raw')

files_to_create = [
    {'name': 'english_utf16.txt', 'content': 'This is some English text.', 'encoding': 'utf-16'},
    {'name': 'russian_utf8.txt', 'content': 'Это немного русского текста.', 'encoding': 'utf-8'},
    {'name': 'french_iso.txt', 'content': 'Ceci est un texte francais.', 'encoding': 'iso-8859-1'},
    {'name': 'german_iso.txt', 'content': 'Das ist ein deutscher Text.', 'encoding': 'ascii'}
]

for file_info in files_to_create:
    file_path = os.path.join(data_raw_dir, file_info['name'])
    with open(file_path, "w", encoding=file_info['encoding']) as f:
        f.write(file_info['content'])
    logging.info(f"File created: {file_path} with encoding {file_info['encoding']}")
    
     