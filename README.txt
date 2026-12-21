FILE SORTER BY KISLOT / СОРТИРОВЩИК ФАЙЛОВ ОТ КИСЛОТА
=================================

Этот скрипт помогает держать папку «Загрузки» в порядке. Он автоматически 
раскладывает скачанные файлы по категориям, чистит временный мусор и 
показывает понятный отчет о том, что было сделано.

This script keeps your Downloads folder organized. It automatically sorts 
files by type, cleans up temporary junk, and generates a clear report of 
what was done.

ВОЗМОЖНОСТИ / FEATURES
-----------------------
- 9 категорий: код, документы, медиа, архивы, софт и другие
- Дубликаты не удаляются, а аккуратно переименовываются
- Перед сортировкой удаляет .tmp, .crdownload и .part
- Генерирует HTML-отчет со статистикой и историей действий
- При первом запуске спрашивает путь, дальше запоминает его

- 9 categories: code, documents, media, archives, software, and more
- Duplicates are renamed instead of overwritten
- Cleans .tmp, .crdownload, and .part files before sorting
- Generates an HTML report with statistics and action history
- Asks for target path on first run, remembers it afterwards

КАК ЗАПУСТИТЬ / HOW TO RUN
---------------------------
1. Установите Python 3.10 или новее
2. Скачайте sorter.py
3. Запустите в терминале: python sorter.py
4. При первом запуске укажите папку для сортировки

1. Install Python 3.10 or newer
2. Download sorter.py
3. Run in terminal: python sorter.py
4. Specify the target folder on first launch

НАСТРОЙКА / CUSTOMIZATION
--------------------------
Чтобы добавить свои форматы, откройте sorter.py и найдите словарь 
CATEGORIES. Просто допишите нужные расширения в подходящую категорию.

To add custom formats, open sorter.py and find the CATEGORIES dictionary. 
Simply append your extensions to the appropriate category.

БЕЗОПАСНОСТЬ / SAFETY
----------------------
Скрипт не трогает папки внутри Загрузок и не удаляет полезные файлы. 
Если какой-то файл занят другой программой, он будет пропущен без ошибок.

The script ignores subfolders inside Downloads and never deletes useful 
files. If a file is locked by another program, it will be skipped safely.