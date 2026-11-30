import os
import time
import psutil
from datetime import datetime, timezone


class SystemMonitor:

    def __init__(self):
        self.process = psutil.Process(os.getpid())
        self.started_at = time.time()

    def get_cpu(self):
        return {
            "system_percent": psutil.cpu_percent(interval=0.5),
            "process_percent": self.process.cpu_percent(interval=0.1),
            "logical_cores": psutil.cpu_count(logical=True),
            "physical_cores": psutil.cpu_count(logical=False),
        }

    def get_memory(self):
        memory = psutil.virtual_memory()
        process_memory = self.process.memory_info()

        return {
            "total_gb": round(memory.total / (1024 ** 3), 2),
            "available_gb": round(memory.available / (1024 ** 3), 2),
            "used_percent": memory.percent,
            "process_rss_mb": round(process_memory.rss / (1024 ** 2), 2),
            "process_vms_mb": round(process_memory.vms / (1024 ** 2), 2),
        }

    def get_disk(self):
        disk = psutil.disk_usage(os.path.abspath(os.sep))

        return {
            "total_gb": round(disk.total / (1024 ** 3), 2),
            "used_gb": round(disk.used / (1024 ** 3), 2),
            "free_gb": round(disk.free / (1024 ** 3), 2),
            "used_percent": disk.percent,
        }

    def get_status(self):
        return {
            "status": "running",
            "process_id": self.process.pid,
            "process_uptime_seconds": round(time.time() - self.started_at, 2),
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "cpu": self.get_cpu(),
            "memory": self.get_memory(),
            "disk": self.get_disk(),
        }


system_monitor = SystemMonitor()
