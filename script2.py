'''
### **Задание 2: Чтение, преобразование и сериализация данных**

1.**Чтение и обработка данных:**

- Напишите скрипт, который будет автоматически читать все файлы из директории `data/raw/`, корректно определяя их кодировки.
- Выполните преобразование данных из каждого файла, заменяя в них все заглавные буквы на строчные и наоборот.
- Сохраните обработанные данные в новые файлы в директорию `data/processed/` с сохранением исходных имен файлов, но добавив к ним суффикс `_processed`.

2.**Сериализация данных:**

- Напишите скрипт для сериализации содержимого всех файлов из директории `data/processed/` в один JSON-файл.
- Включите в этот JSON-файл следующую информацию:

  - Имя файла.
  - Исходный текст.
  - Преобразованный текст.
  - Размер файла в байтах.
  - Дата последнего изменения файла.
- Сохраните JSON-файл в директорию `output/` с именем `processed_data.json`.
'''

# Задание 2 - Чтение, преобразование и сериализация данных
import os
import json
import chardet
import logging

# Настройка логирования с записью в файл app.log в директории logs, в формате {[дата: время: путь к файлу: номер строки: сообщение}
logging.basicConfig(filename='project_root/logs/app.log', level=logging.INFO, format='[%(asctime)s: %(pathname)s: %(lineno)d] %(message)s')

# Директории для чтения и записи данных
raw_dir = 'project_root/data/raw/'
processed_dir = 'project_root/data/processed/'
output_dir = 'project_root/output/'

# Чтение и обработка данных
processed_data = [] # Список для хранения информации о каждом файле для сериализации

for filename in os.listdir(raw_dir):
    file_path = os.path.join(raw_dir, filename)
    
    # Определение кодировки и чтение файла
    with open(file_path, 'rb') as f:
        raw_data = f.read()
        encoding = chardet.detect(raw_data)['encoding']
    logging.info(f"Detected encoding for {filename}: {encoding}")
        
    # Чтение файла с определенной кодировкой
    with open(file_path, 'r', encoding=encoding) as f:
        original_text = f.read()
    logging.info(f"Read {filename} with encoding {encoding}")

    
    # Преобразование текста (замена заглавных на строчные и наоборот)
    transformed_text = ''.join([char.lower() if char.isupper() else char.upper() for char in original_text])
    
    # Сохранение обработанных данных в новый файл
    processed_filename = f"{os.path.splitext(filename)[0]}_processed{os.path.splitext(filename)[1]}"
    processed_file_path = os.path.join(processed_dir, processed_filename)
    with open(processed_file_path, 'w', encoding='utf-8') as f:
        f.write(transformed_text)
    logging.info(f"Processed file saved: {processed_file_path}")
    
    # Сбор информации для сериализации
    file_info = {
        'filename': filename,
        'original_text': original_text,
        'transformed_text': transformed_text,
        'file_size': os.path.getsize(file_path),
        'last_modified': os.path.getmtime(file_path)
    }
    processed_data.append(file_info)

# Сериализация данных в JSON-файл
with open(os.path.join(output_dir, 'processed_data.json'), 'w', encoding='utf-8') as f:
    for file_info in processed_data:
        f.write(json.dumps(file_info, ensure_ascii=False, indent=2) + '\n')
logging.info(f"Serialized processed data to JSON file: {os.path.join(output_dir, 'processed_data.json')}")