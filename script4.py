'''
КЛАСС FileInfo для управления информацией о файлах и операциями
сериализации/десериализации в формат JSON с полной поддержкой валидации по JSON Schema.

ФУНКЦИОНАЛЬНОСТЬ:

1. РАБОТА С ПОЛЬЗОВАТЕЛЬСКИМИ КЛАССАМИ И JSON
   
   Класс FileInfo хранит информацию о файлах:
   - Имя файла (filename): строковое представление названия файла
   - Полный путь к файлу (filepath): абсолютный путь к файлу на файловой системе
   - Размер файла (size): размер в байтах
   - Дата создания (created): время создания файла в формате ISO 8601
   - Дата последнего изменения (modified): время последнего изменения в формате ISO 8601
   
   Методы класса позволяют:
   - Собирать информацию о всех файлах в директории (collect_files_info)
   - Сериализовать объекты в JSON (save_to_json)
   - Десериализовать JSON обратно в объекты (load_from_json)
   - Преобразовывать объекты в словари и обратно (to_dict, from_dict)

2. ВАЛИДАЦИЯ JSON С ИСПОЛЬЗОВАНИЕМ JSON SCHEMA
   
   Модуль использует JSON Schema для проверки структуры и целостности данных.
   
   JSON Schema определяет следующую структуру:
   - Массив объектов
   - Каждый объект содержит все требуемые поля (filename, filepath, size, created, modified)
   - Все поля имеют правильные типы данных
   - Размер файла должен быть неотрицательным целым числом
   - Даты должны соответствовать формату ISO 8601
   
   Методы валидации:
   - validate_json(): проверяет валидность JSON по схеме
   - validate_and_deserialize(): комбинированная валидация и десериализация
   - Обработка всех возможных ошибок валидации с подробными отчетами
'''
import os
import json
import datetime
from pathlib import Path
from typing import List, Dict, Any, Optional

# ===== JSON SCHEMA =====

FILE_INFO_SCHEMA = {
    "$schema": "http://json-schema.org/draft-07/schema#",
    "title": "FileInfo Schema",
    "description": "Схема валидации информации о файлах",
    "type": "array",
    "items": {
        "type": "object",
        "properties": {
            "filename": {
                "type": "string",
                "description": "Имя файла"
            },
            "filepath": {
                "type": "string",
                "description": "Полный путь к файлу"
            },
            "size": {
                "type": "integer",
                "description": "Размер файла в байтах",
                "minimum": 0
            },
            "created": {
                "type": "string",
                "format": "date-time",
                "description": "Дата создания файла (ISO 8601)"
            },
            "modified": {
                "type": "string",
                "format": "date-time",
                "description": "Дата последнего изменения файла (ISO 8601)"
            }
        },
        "required": ["filename", "filepath", "size", "created", "modified"],
        "additionalProperties": False
    }
}

# КЛАСС FileInfo для управления информацией о файлах и операциями сериализации

class FileInfo:
    """Класс для управления информацией о файлах и операциями сериализации"""
    
    def __init__(self, filename: str, filepath: str, size: int, created: str, modified: str):
        """Инициализация объекта FileInfo"""
        self.filename = filename
        self.filepath = filepath
        self.size = size
        self.created = created
        self.modified = modified
    
    def to_dict(self) -> Dict[str, Any]:
        """Преобразование в словарь для JSON сериализации"""
        return {
            'filename': self.filename,
            'filepath': self.filepath,
            'size': self.size,
            'created': self.created,
            'modified': self.modified
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'FileInfo':
        """Создание объекта FileInfo из словаря"""
        try:
            return cls(
                filename=data['filename'],
                filepath=data['filepath'],
                size=data['size'],
                created=data['created'],
                modified=data['modified']
            )
        except KeyError as e:
            raise ValueError(f"Отсутствует обязательное поле: {e}")
    
    def __repr__(self) -> str:
        return f"FileInfo(filename={self.filename}, size={self.size} bytes)"
    
    # Статические методы для сбора информации
    
    @staticmethod
    def collect_files_info(directory: str) -> List['FileInfo']:
        """
        Собирает информацию о всех файлах в директории
        
        Args:
            directory: Путь к директории
            
        Returns:
            Список объектов FileInfo
        """
        file_info_list = []
        
        try:
            if not os.path.exists(directory):
                raise FileNotFoundError(f"Директория не существует: {directory}")
            
            if not os.path.isdir(directory):
                raise NotADirectoryError(f"Это не директория: {directory}")
            
            for filename in os.listdir(directory):
                file_path = os.path.join(directory, filename)
                
                # Пропускаем подпапки
                if not os.path.isfile(file_path):
                    continue
                
                try:
                    stat_info = os.stat(file_path)
                    full_path = os.path.abspath(file_path)
                    created = datetime.datetime.fromtimestamp(stat_info.st_ctime).isoformat()
                    modified = datetime.datetime.fromtimestamp(stat_info.st_mtime).isoformat()
                    
                    file_info = FileInfo(
                        filename=filename,
                        filepath=full_path,
                        size=stat_info.st_size,
                        created=created,
                        modified=modified
                    )
                    
                    file_info_list.append(file_info)
                
                except (OSError, IOError) as e:
                    print(f"⚠ Ошибка при чтении файла {filename}: {e}")
                    continue
        
        except (FileNotFoundError, NotADirectoryError, PermissionError) as e:
            print(f"✗ Ошибка при доступе к директории: {e}")
            return []
        
        except Exception as e:
            print(f"✗ Неожиданная ошибка при сборе информации: {e}")
            return []
        
        return file_info_list
    
    # Статические методы для сериализации и валидации
    
    @staticmethod
    def save_to_json(file_info_list: List['FileInfo'], output_file: str) -> bool:
        """
        Сохраняет список FileInfo в JSON файл
        
        Args:
            file_info_list: Список объектов FileInfo
            output_file: Путь к выходному JSON файлу
            
        Returns:
            True если успешно, False если ошибка
        """
        try:
            # Создаём директорию если её нет
            os.makedirs(os.path.dirname(output_file), exist_ok=True)
            
            data = [info.to_dict() for info in file_info_list]
            
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            
            print(f"✓ Данные успешно сохранены в: {output_file}")
            return True
        
        except PermissionError:
            print(f"✗ Ошибка: нет прав на запись в файл {output_file}")
            return False
        
        except IOError as e:
            print(f"✗ Ошибка при записи файла: {e}")
            return False
        
        except Exception as e:
            print(f"✗ Неожиданная ошибка при сохранении JSON: {e}")
            return False
    
    @staticmethod
    def save_schema(schema: Dict[str, Any], output_file: str) -> bool:
        """
        Сохраняет JSON Schema в файл
        
        Args:
            schema: JSON Schema словарь
            output_file: Путь к выходному файлу
            
        Returns:
            True если успешно, False если ошибка
        """
        try:
            os.makedirs(os.path.dirname(output_file), exist_ok=True)
            
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(schema, f, indent=2, ensure_ascii=False)
            
            print(f"✓ JSON Schema сохранена в: {output_file}")
            return True
        
        except Exception as e:
            print(f"✗ Ошибка при сохранении Schema: {e}")
            return False
    
    # Статические методы для десериализации 
    
    @staticmethod
    def load_from_json(json_file: str) -> tuple[List['FileInfo'], bool]:
        """
        Загружает данные из JSON файла в объекты FileInfo
        
        Args:
            json_file: Путь к JSON файлу
            
        Returns:
            Кортеж (список объектов FileInfo, флаг успеха)
        """
        try:
            if not os.path.exists(json_file):
                raise FileNotFoundError(f"JSON файл не найден: {json_file}")
            
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            if not isinstance(data, list):
                raise ValueError("JSON должен содержать массив объектов")
            
            file_info_list = []
            errors = []
            
            for idx, item in enumerate(data):
                try:
                    file_info = FileInfo.from_dict(item)
                    file_info_list.append(file_info)
                
                except (ValueError, KeyError) as e:
                    errors.append(f"Элемент {idx}: {e}")
            
            if errors:
                print("⚠ Предупреждения при загрузке:")
                for error in errors:
                    print(f"  - {error}")
            
            print(f"✓ Данные успешно загружены. Объектов: {len(file_info_list)}")
            return file_info_list, True
        
        except FileNotFoundError as e:
            print(f"✗ Ошибка: {e}")
            return [], False
        
        except json.JSONDecodeError as e:
            print(f"✗ Ошибка парсинга JSON: {e}")
            return [], False
        
        except ValueError as e:
            print(f"✗ Ошибка структуры данных: {e}")
            return [], False
        
        except Exception as e:
            print(f"✗ Неожиданная ошибка при загрузке JSON: {e}")
            return [], False
    
    # Статические методы для валидации JSON по JSON Schema
    
    @staticmethod
    def validate_json(json_file: str, schema: Dict[str, Any]) -> bool:
        """
        Проверяет валидность JSON файла по JSON Schema
        
        Args:
            json_file: Путь к JSON файлу
            schema: JSON Schema словарь
            
        Returns:
            True если валиден, False если ошибка
        """
        try:
            import jsonschema
        except ImportError:
            print("✗ Ошибка: библиотека 'jsonschema' не установлена")
            print("  Установите: pip install jsonschema")
            return False
        
        try:
            if not os.path.exists(json_file):
                raise FileNotFoundError(f"JSON файл не найден: {json_file}")
            
            with open(json_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # Валидация по schema
            jsonschema.validate(instance=data, schema=schema)
            print(f"✓ JSON файл валиден!")
            return True
        
        except FileNotFoundError as e:
            print(f"✗ Ошибка: {e}")
            return False
        
        except json.JSONDecodeError as e:
            print(f"✗ Ошибка парсинга JSON: {e.msg}")
            return False
        
        except jsonschema.ValidationError as e:
            print(f"✗ Ошибка валидации JSON Schema:")
            print(f"  Сообщение: {e.message}")
            print(f"  Путь: {'.'.join(str(p) for p in e.path) or 'корень'}")
            return False
        
        except jsonschema.SchemaError as e:
            print(f"✗ Ошибка в самой schema: {e.message}")
            return False
        
        except Exception as e:
            print(f"✗ Неожиданная ошибка при валидации: {e}")
            return False
    
    @staticmethod
    def validate_and_deserialize(json_file: str, schema: Dict[str, Any]) -> tuple[Optional[List['FileInfo']], bool]:
        """
        Проверяет валидность и десериализует JSON
        
        Args:
            json_file: Путь к JSON файлу
            schema: JSON Schema словарь
            
        Returns:
            Кортеж (список объектов FileInfo или None, флаг успеха)
        """
        # Сначала валидируем
        if not FileInfo.validate_json(json_file, schema):
            return None, False
        
        # Затем загружаем
        data, success = FileInfo.load_from_json(json_file)
        return data if success else None, success


# ПРИМЕР ИСПОЛЬЗОВАНИЯ

if __name__ == "__main__":
    print("=" * 70)
    print("Сериализация и валидация JSON")
    print("=" * 70 + "\n")
    
    # Директории
    processed_dir = 'project_root/data/processed/'
    output_dir = 'project_root/output/'
    
    json_output = os.path.join(output_dir, 'file_info.json')
    schema_output = os.path.join(output_dir, 'file_info_schema.json')
    
    # 1. Сохранение JSON Schema
    print("Сохранение JSON Schema...")
    FileInfo.save_schema(FILE_INFO_SCHEMA, schema_output)
    print()
    
    # 2. Сбор информации о файлах
    print("Сбор информации о файлах...")
    file_info_list = FileInfo.collect_files_info(processed_dir)
    print(f"   Найдено файлов: {len(file_info_list)}\n")
    
    # 3. Сохранение в JSON
    print("Сохранение данных в JSON...")
    FileInfo.save_to_json(file_info_list, json_output)
    print()
    
    # 4. Загрузка и десериализация
    print("Загрузка и десериализация...")
    loaded_data, success = FileInfo.load_from_json(json_output)
    print()
    
    # 5. Валидация JSON
    print("Валидация JSON по Schema...")
    FileInfo.validate_json(json_output, FILE_INFO_SCHEMA)
    print()
    
    # 6. Полная валидация и десериализация
    print("Полная валидация и десериализация...")
    validated_data, validation_success = FileInfo.validate_and_deserialize(json_output, FILE_INFO_SCHEMA)
    
    if validation_success and validated_data:
        print(f"   ✓ Все {len(validated_data)} объектов успешно прошли валидацию!\n")
