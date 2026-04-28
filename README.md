# HR Scoring (Streamlit)

Локальное приложение для автоматического прескоринга кандидатов по вакансии:
- загрузка PDF-резюме (можно несколько),
- парсинг текста через `pdfplumber`,
- оценка через OpenAI API,
- итоговый `score` 0..100 по настраиваемым весам (hard/experience/soft),
- сохранение истории результатов.

## Быстрый старт (Windows / PowerShell)

Создать и активировать виртуальное окружение:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Создать `.env`:

```powershell
copy .env.example .env
notepad .env
```

Запуск:

```powershell
streamlit run app.py
```

## Переменные окружения

- `OPENAI_API_KEY` — ключ доступа
- `OPENAI_MODEL` — модель (по умолчанию в примере `gpt-4.1-mini`)

## История результатов

Файл истории пишется в `data/history.jsonl` (по одной записи на оценку).
