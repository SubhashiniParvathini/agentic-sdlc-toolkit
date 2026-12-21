"""Assign local web ports from project.json records, without a separate registry."""
from __future__ import annotations

import errno
import json
import os
import socket
from pathlib import Path
from tempfile import NamedTemporaryFile

if os.name == "nt":
    import msvcrt
else:
    import fcntl

FIRST_PORT = 8000


def reserved_ports(folder: Path) -> set[int]:
    ports = set()
    for path in folder.parent.glob("*/project.json"):
        if path.parent == folder or path.parent.is_symlink():
            continue
        try:
            project = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            raise ValueError(f"Cannot check port reservations: invalid JSON in {path}") from error
        port = (project.get("runtime") or {}).get("port")
        if type(port) is int:
            ports.add(port)
    return ports


def can_bind(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        if hasattr(socket, "SO_EXCLUSIVEADDRUSE"):  # Windows
            probe.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        try:
            probe.bind(("127.0.0.1", port))
        except OSError as error:
            if error.errno in {errno.EADDRINUSE, errno.EACCES}:
                return False
            raise
        return True


def next_available(reserved: set[int]) -> int:
    for port in range(FIRST_PORT, 65536):
        if port not in reserved and can_bind(port):
            return port
    raise ValueError(f"No free local TCP port from {FIRST_PORT} through 65535.")


def assign_port(folder: Path) -> int | None:
    """Persist the first assignment only. A command without {port} needs no port."""
    path = folder / "project.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    runtime = manifest.get("runtime") or {}
    if "{port}" not in runtime.get("run", []):
        return None
    port = runtime.get("port")
    if port is not None:
        if type(port) is not int or not 1 <= port <= 65535:
            raise ValueError("Set runtime.port to a valid number or remove it for automatic allocation.")
        return port

    # A process exit releases the lock, even if the launcher was interrupted.
    with (folder.parent / ".port-allocation.lock").open("a+b") as lock:
        if os.name == "nt":
            msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
        else:
            fcntl.flock(lock, fcntl.LOCK_EX)
        # Another launcher may have assigned this project while we waited.
        manifest = json.loads(path.read_text(encoding="utf-8"))
        runtime = manifest["runtime"]
        if runtime.get("port") is not None:
            return runtime["port"]
        port = next_available(reserved_ports(folder))
        runtime["port"] = port
        with NamedTemporaryFile("w", dir=folder, encoding="utf-8", delete=False) as temp:
            temp.write(json.dumps(manifest, indent=2) + "\n")
        try:
            Path(temp.name).replace(path)
        finally:
            Path(temp.name).unlink(missing_ok=True)
        return port
