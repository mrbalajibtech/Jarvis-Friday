# J.A.R.V.I.S

A Windows voice assistant with an offline fast command path, safe desktop automation, persistent local memory/reminders, and optional OpenRouter planning.

## Install and run (Windows PowerShell)

```powershell
cd C:\Users\Admin\Downloads\JARVIS
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
copy .env.example .env
python main.py
```

Set `OPENROUTER_API_KEY` in `.env` to enable natural-language planning, vision, and coding help. Without it, local commands still work.

Run safe validation with `python test_all.py`, `python test_brain.py`, and `python -m compileall .`.
