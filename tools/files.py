from pathlib import Path
import shutil
from config.settings import ROOT

_PROTECTED = {Path(r"C:\Windows"), Path(r"C:\Program Files"), Path(r"C:\Program Files (x86)")}


def safe_path(path_text):
    value = Path(str(path_text or ".")).expanduser()
    if not value.is_absolute(): value = ROOT / value
    return value.resolve()

def _protected(path: Path) -> bool:
    return any(path == base or base in path.parents for base in _PROTECTED)


def list_files(path_text="."):
    p = safe_path(path_text)

    if not p.exists():
        return {"error": "Path does not exist"}

    if not p.is_dir():
        return {"error": "Path is not a directory"}

    return {
        "path": str(p),
        "items": [
            {
                "name": x.name,
                "type": "folder" if x.is_dir() else "file",
            }
            for x in sorted(
                p.iterdir(),
                key=lambda x: (not x.is_dir(), x.name.lower()),
            )
        ][:100],
    }


def read_file(path_text):
    p = safe_path(path_text)

    if not p.exists() or not p.is_file():
        return "File not found."

    return p.read_text(encoding="utf-8", errors="replace")[:12000]


def create_file(path_text, text=""):
    p = safe_path(path_text)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(str(text), encoding="utf-8")
    return True

def write_file(path_text, text="", append=False):
    p = safe_path(path_text)
    if _protected(p): raise PermissionError("System folders are protected.")
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("a" if append else "w", encoding="utf-8") as handle: handle.write(str(text))
    return True


def delete_path(path_text):
    p = safe_path(path_text)

    if not p.exists():
        return False

    if _protected(p): raise PermissionError("System folders are protected.")

    if p.is_dir():
        shutil.rmtree(p)
    else:
        p.unlink()

    return True


def move_path(src, dst):
    source, destination = safe_path(src), safe_path(dst)
    if _protected(source) or _protected(destination): raise PermissionError("System folders are protected.")
    shutil.move(str(source), str(destination))
    return True

def copy_path(src, dst):
    source, destination = safe_path(src), safe_path(dst)
    if _protected(source) or _protected(destination): raise PermissionError("System folders are protected.")
    if source.is_dir(): shutil.copytree(source, destination, dirs_exist_ok=False)
    else: shutil.copy2(source, destination)
    return True
