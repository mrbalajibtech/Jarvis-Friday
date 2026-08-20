import os
import shutil
import subprocess


def _find_executable(candidates):
    """Return the first usable executable path."""
    for candidate in candidates:
        if os.path.isfile(candidate):
            return candidate

    for candidate in candidates:
        found = shutil.which(candidate)
        if found:
            return found

    return None


def open_app(target):
    target = str(target or "").lower().strip()

    app_paths = {
        "chrome": [
            os.path.expandvars(
                r"%PROGRAMFILES%\Google\Chrome\Application\chrome.exe"
            ),
            os.path.expandvars(
                r"%PROGRAMFILES(X86)%\Google\Chrome\Application\chrome.exe"
            ),
            os.path.expandvars(
                r"%LOCALAPPDATA%\Google\Chrome\Application\chrome.exe"
            ),
            "chrome.exe",
            "chrome",
        ],

        "notepad": [
            r"C:\Windows\System32\notepad.exe",
            "notepad.exe",
        ],

        "calculator": [
            r"C:\Windows\System32\calc.exe",
            "calc.exe",
        ],

        "paint": [
            r"C:\Windows\System32\mspaint.exe",
            "mspaint.exe",
        ],

        "explorer": [
            r"C:\Windows\explorer.exe",
            "explorer.exe",
        ],

        "taskmgr": [
            r"C:\Windows\System32\Taskmgr.exe",
            "taskmgr.exe",
        ],

        "cmd": [
            r"C:\Windows\System32\cmd.exe",
            "cmd.exe",
        ],

        "powershell": [
            r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe",
            "powershell.exe",
        ],

        "vscode": [
            os.path.expandvars(
                r"%LOCALAPPDATA%\Programs\Microsoft VS Code\Code.exe"
            ),
            os.path.expandvars(
                r"%PROGRAMFILES%\Microsoft VS Code\Code.exe"
            ),
            "code.exe",
            "code",
        ],
    }

    if target == "settings":
        try:
            subprocess.Popen(
                ["explorer.exe", "ms-settings:"], shell=False,
            )
            return True
        except Exception:
            return False

    candidates = app_paths.get(target)

    if not candidates:
        return False

    executable = _find_executable(candidates)

    if not executable:
        return False

    try:
        subprocess.Popen(
            [executable],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
        )
        return True
    except Exception:
        return False
