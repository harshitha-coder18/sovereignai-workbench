import asyncio
import shutil
import time

from app.config import settings
from app.storage.audit_logger import audit_logger


class SandboxError(Exception):
    pass


class PythonSandbox:

    MAX_OUTPUT_SIZE = 10000
    IMAGE = "python:3.13-slim"

    async def execute(self, code: str):
        if not isinstance(code, str) or not code.strip():
            raise SandboxError("Code cannot be empty.")

        if len(code) > settings.SANDBOX_MAX_CODE_SIZE:
            raise SandboxError("Code exceeds the configured size limit.")

        docker = shutil.which("docker")

        if not docker:
            raise SandboxError(
                "Docker is not installed. Sandbox execution is unavailable."
            )

        network = (
            "bridge"
            if settings.SANDBOX_NETWORK_ENABLED
            else "none"
        )

        command = [
            docker,
            "run",
            "--rm",
            "--network", network,
            "--memory", settings.SANDBOX_MEMORY_LIMIT,
            "--cpus", settings.SANDBOX_CPU_LIMIT,
            "--pids-limit", "64",
            "--read-only",
            "--tmpfs", "/tmp:rw,noexec,nosuid,size=16m",
            "--security-opt", "no-new-privileges",
            "--cap-drop", "ALL",
            "--user", "65534:65534",
            "--env", "PYTHONDONTWRITEBYTECODE=1",
            "--env", "PYTHONUNBUFFERED=1",
            self.IMAGE,
            "python",
            "-I",
            "-c",
            code,
        ]

        process = None
        started_at = time.perf_counter()

        try:
            process = await asyncio.create_subprocess_exec(
                *command,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )

            stdout, stderr = await asyncio.wait_for(
                process.communicate(),
                timeout=settings.SANDBOX_TIMEOUT,
            )

            return {
                "success": process.returncode == 0,
                "stdout": stdout.decode(errors="replace")[
                    :self.MAX_OUTPUT_SIZE
                ],
                "stderr": stderr.decode(errors="replace")[
                    :self.MAX_OUTPUT_SIZE
                ],
                "exit_code": process.returncode,
            }

        except asyncio.TimeoutError:
            if process and process.returncode is None:
                process.kill()
                await process.wait()

            return {
                "success": False,
                "stdout": "",
                "stderr": "Execution timed out.",
                "exit_code": -1,
            }

        except Exception as exc:
            raise SandboxError(
                f"Sandbox execution failed: {exc}"
            ) from exc


python_sandbox = PythonSandbox()

