import os
import platform
import psutil
from datetime import datetime


def system_info():
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage(os.path.expanduser("~"))

    return {
        "time": datetime.now().strftime("%I:%M %p"),
        "os": platform.platform(),
        "cpu_percent": psutil.cpu_percent(interval=0.5),
        "ram_percent": mem.percent,
        "ram_gb": round(mem.total / (1024 ** 3), 1),
        "disk_percent": disk.percent,
        "hostname": platform.node(),
        "python": platform.python_version(),
    }
