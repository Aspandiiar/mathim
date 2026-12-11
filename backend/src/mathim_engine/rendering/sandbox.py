import os
import selectors
import subprocess
import time
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Literal

from mathim_engine.config import settings

MAX_VIDEO = 32 * 1024 * 1024
MAX_REPORT = 64 * 1024

# Only these two streams cross the container boundary. Never extract a
# container-provided archive or let the scene write to a host directory.
ENTRYPOINT = """
set -eu
cat > scene.py
manimgx "$1" scene.py >&2
if [ "$1" = render ]; then
    test -f GeneratedScene.mp4 && test ! -L GeneratedScene.mp4
    cat GeneratedScene.mp4
fi
"""


@dataclass
class ExecutionResult:
    returncode: int
    stdout: str
    stderr: str
    elapsed_time: float

    @property
    def success(self) -> bool:
        return self.returncode == 0


class SandboxRunner:
    def __init__(self, image: str = "mathim-renderer:0.1", timeout: int = 180):
        self.image = image
        self.timeout = timeout

    def run(
        self, workspace: Path, action: Literal["inspect", "render"], filename: str = "scene.py"
    ) -> ExecutionResult:
        if action not in {"inspect", "render"} or Path(filename).name != filename:
            raise ValueError("Invalid renderer request")

        name = f"mathim-{uuid.uuid4().hex}"
        command = [
            "docker", "run", "--rm", "-i", "--name", name,
            "--runtime", settings.render_runtime, "--network=none",
            "--cpus=2", "--memory=2g", "--memory-swap=2g", "--shm-size=256m", "--pids-limit=128",
            "--cap-drop=ALL", "--security-opt=no-new-privileges", "--user=1000:1000",
            "--read-only", "--tmpfs=/tmp:rw,noexec,nosuid,nodev,size=256m",
            "--tmpfs=/workspace:rw,noexec,nosuid,nodev,size=128m,uid=1000,gid=1000",
            "--workdir=/workspace", "--ulimit=nofile=256:256",
            "--ulimit=fsize=134217728:134217728", "--log-driver=none",
            "--pull=never", "--init", "-e", "HOME=/tmp", "-e", "PYTHONDONTWRITEBYTECODE=1",
            "--entrypoint=/bin/sh", self.image, "-c", ENTRYPOINT, "renderer", action,
        ]
        start = time.monotonic()
        deadline = start + self.timeout
        video, report = bytearray(), bytearray()
        with (workspace / filename).open("rb") as source:
            process = subprocess.Popen(command, stdin=source, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            with selectors.DefaultSelector() as selector:
                selector.register(process.stdout, selectors.EVENT_READ, (video, MAX_VIDEO))
                selector.register(process.stderr, selectors.EVENT_READ, (report, MAX_REPORT))
                while selector.get_map():
                    remaining = deadline - time.monotonic()
                    if remaining <= 0:
                        raise TimeoutError("Renderer timed out")
                    for key, _ in selector.select(remaining):
                        chunk = os.read(key.fd, 65536)
                        if not chunk:
                            selector.unregister(key.fileobj)
                            continue
                        buffer, limit = key.data
                        if len(buffer) + len(chunk) > limit:
                            raise ValueError("Renderer output exceeded its limit")
                        buffer.extend(chunk)
            status = process.wait(timeout=max(0, deadline - time.monotonic()))
            message = report.decode("utf-8", errors="replace")
            if status == 0 and action == "render":
                if video[4:8] != b"ftyp":
                    raise ValueError("Renderer returned an invalid MP4")
                (workspace / "GeneratedScene.mp4").write_bytes(video)
            return ExecutionResult(status, message, message if status else "", time.monotonic() - start)
        except (TimeoutError, subprocess.TimeoutExpired, ValueError) as exc:
            return ExecutionResult(1, "", str(exc), time.monotonic() - start)
        finally:
            process.kill()
            process.wait()
            process.stdout.close()
            process.stderr.close()
            subprocess.run(["docker", "rm", "-f", name], stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL, timeout=15, check=False)
