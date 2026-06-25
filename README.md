# MD Convert

Конвертер Markdown-файлов в DOCX (Word) и HTML.

## Зависимости

- Python 3.8+
- `python-docx` — для конвертации в DOCX
- `markdown` — для конвертации в HTML

## Установка виртуального окружения

### Windows

```cmd
python -m venv venv
venv\Scripts\activate
pip install python-docx markdown
```

### Linux / macOS

```bash
python3 -m venv venv
source venv/bin/activate
pip install python-docx markdown
```

Для сохранения зависимостей:

```bash
pip freeze > requirements.txt
```

Повторная установка из `requirements.txt`:

```bash
pip install -r requirements.txt
```

## Запуск

### Конвертация в DOCX

```bash
# Один файл
python md_to_docx.py document.md

# Папка с .md файлами
python md_to_docx.py ./tcm_modules

# С указанием выходной папки
python md_to_docx.py ./tcm_modules -o ./output_docx
```

### Конвертация в HTML

```bash
# Один файл
python md_to_html.py document.md

# Папка с .md файлами
python md_to_html.py ./tcm_modules

# С указанием выходной папки
python md_to_html.py ./tcm_modules -o ./output_html
```

## Остановка виртуального окружения

```bash
deactivate
```

Команда работает одинаково на Windows и Linux — просто введите `deactivate` в терминале.

## Удаление виртуального окружения

### Windows

```cmd
rmdir /s /q venv
```

### Linux / macOS

```bash
rm -rf venv
```
