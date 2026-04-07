'''
### **Задание 3: Работа с резервными копиями и восстановлением данных**


1.**Создание резервной копии:**

- Напишите скрипт, который автоматически создаст архив резервной копии всех файлов из директории `data/` и сохранит его в директорию `backups/` с именем `backup_<дата>.zip`, где `<дата>` — текущая дата в формате `YYYYMMDD`.

2.**Восстановление данных:**

- Напишите скрипт для разархивирования и восстановления данных из созданного архива резервной копии. Убедитесь, что все файлы восстановлены в соответствующие директории, и их содержимое не повреждено.

'''

# Задание 3 - Работа с резервными копиями и восстановлением данных      
import zipfile
import datetime
import os
import logging

# Настройка логирования с записью в файл app.log в директории logs, в формате {[дата: время: путь к файлу: номер строки: сообщение}
logging.basicConfig(filename='project_root/logs/app.log', level=logging.INFO, format='[%(asctime)s: %(pathname)s: %(lineno)d] %(message)s')

# Директории для чтения и записи данных
data_dir = 'project_root/data/'
backups_dir = 'project_root/backups/'

# Создание архива резервной копии
def create_backup():
    '''Создает архив резервной копии всех файлов из директории data/ в директорию backups/ с именем backup_<дата>.zip '''
    date = datetime.datetime.now().strftime("%Y%m%d")
    backup_filename = f"backup_{date}.zip"
    backup_path = os.path.join(backups_dir, backup_filename)
    
    with zipfile.ZipFile(backup_path, 'w') as zipf:
        for root, dirs, files in os.walk(data_dir):
            for file in files:
                file_path = os.path.join(root, file)
                zipf.write(file_path, os.path.relpath(file_path, data_dir))
    logging.info(f"Backup created: {backup_path}")

# Восстановление данных из архива
def restore_from_backup(backup_path):
        '''Разархивирует и восстанавливает данные из созданного архива резервной копии.'''
        with zipfile.ZipFile(backup_path, 'r') as zipf:
            zipf.extractall(data_dir)
        logging.info(f"Data restored from backup: {backup_path}")

# Создание резервной копии
create_backup()

# Восстановление данных из архива (пример использования)
# backup_path = os.path.join(backups_dir, 'backup_20240601.zip')
# restore_from_backup(backup_path)


