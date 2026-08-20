# F.R.I.D.A.Y.

An independent Windows desktop AI assistant with a cinematic red-and-gold command-center interface. The palette is an original futuristic treatment: deep black/charcoal surfaces, restrained red active states, and metallic gold telemetry.

## Install and run

```powershell
cd C:\Users\Admin\Downloads\JARVIS\Friday
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
copy .env.example .env
python main.py
```

Set `OPENROUTER_API_KEY` in `.env` for AI planning and camera/screen vision. Local commands, UI, camera preview, memory, reminders, browser searches, and system telemetry do not require it.

Run safe diagnostics:

```powershell
python test_friday.py
```

## Safety

FRIDAY does not execute arbitrary shell text. Windows shutdown/restart is intentionally disabled pending a dedicated UI confirmation flow. Camera and screenshots are sent to the vision provider only for explicit vision requests.
