"""Run an app, test projects independently, or inspect their SDLC progress."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

from scripts import checkpoint, ports

ROOT = Path(__file__).resolve().parent


def confirm(prompt: str, default: bool) -> bool:
    """Treat unavailable interactive input as the prompt's default."""
    if not sys.stdin.isatty():
        return default
    try:
        response = input(prompt).strip().lower()
    except EOFError:
        return default
    if not response:
        return default
    return response in {"y", "yes"}


def check_dependencies(app: Path, filename: str) -> None:
    """Let pip check installed versions without contacting a package index."""
    if not (app / filename).resolve().is_relative_to(app.resolve()) or not (app / filename).is_file():
        raise ValueError(f"Missing dependency file: {app / filename}")
    install = [sys.executable, "-m", "pip", "install", "-r", filename]
    check = subprocess.run(
        [*install, "--dry-run", "--no-index", "--disable-pip-version-check"],
        cwd=app, capture_output=True,
    )
    if check.returncode == 0:
        return
    print(f"Dependencies need attention. From {app}, run: \"{sys.executable}\" -m pip install -r {filename}")
    if not confirm("Install now? [y/N] ", default=False):
        raise ValueError("Installation skipped. Use a virtual environment if your Python requires one.")
    subprocess.run(install, cwd=app, check=True)


def launch_port(folder: Path) -> int | None:
    port = ports.assign_port(folder)
    if port is None:
        return None
    reserved = ports.reserved_ports(folder)
    if port not in reserved and ports.can_bind(port):
        return port

    alternative = ports.next_available(reserved | {port})
    print(f"Port {port} is busy or reserved by another project.")
    if not confirm(f"Use {alternative} for this run only? [Y/n] ", default=True):
        raise ValueError("Startup cancelled. The saved port is unchanged.")
    print(f"Using temporary port {alternative}. Saved port: {port}.")
    return alternative


def execute(folder: Path, manifest: dict, action: str) -> int:
    runtime = manifest.get("runtime") or {}
    command = runtime.get(action)
    if not command:
        raise ValueError(f"No {action} command yet. Check {folder.name}/project.json or resume the project.")
    if not isinstance(command, list) or not all(isinstance(part, str) for part in command):
        raise ValueError(f"runtime.{action} must be a list of command arguments.")
    app = (folder / manifest["application_path"]).resolve()
    if not app.is_relative_to(folder.resolve()) or not app.is_dir():
        raise ValueError("Expected an application folder inside the project.")
    args = command.copy()
    if args[0] == "python":
        args[0] = sys.executable
        requirements = runtime.get(f"{action}_requirements")
        if requirements:
            check_dependencies(app, requirements)
    if "{port}" in args:
        port = launch_port(folder) if action == "run" else runtime.get("port")
        if type(port) is not int or not 1 <= port <= 65535:
            raise ValueError("No valid port configured. Run the app first to assign one.")
        args = [str(port) if part == "{port}" else part for part in args]
        if action == "run":
            print(f"Starting {manifest['project_name']} at http://127.0.0.1:{port}/ (Ctrl+C to stop)", flush=True)
    return subprocess.run(args, cwd=app).returncode


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, usage="%(prog)s [run] PROJECT | test [PROJECT] | status [PROJECT]")
    parser.add_argument("action", help="Project folder name, test or status")
    parser.add_argument("project", nargs="?", help="Limit test or status to one project")
    args = parser.parse_args()
    action, project = args.action, args.project
    if action not in {"test", "status"}:
        if project and action != "run":
            parser.error("To start an app, pass just its project ID.")
        action, project = "run", project or action
    projects = {
        p.parent.name: p.parent for p in sorted((ROOT / "projects").glob("*/project.json"))
        if not p.parent.is_symlink()
    }
    if project and project not in projects:
        parser.error(f"Unknown project: {project}. Available: {', '.join(projects) or 'none'}")

    failed = False
    checked = 0
    for name in [project] if project else projects:
        folder = projects[name]
        try:
            if action == "status":
                print(checkpoint.summary(folder))
                checked += 1
                continue
            manifest = json.loads((folder / "project.json").read_text(encoding="utf-8"))
            if manifest["project_id"] != name:
                raise ValueError("Folder name does not match project.json.")
            if action == "test" and not project and not (manifest.get("runtime") or {}).get("test"):
                print(f"{name}: skipped (no test command configured)")
                continue
            checked += 1
            if action == "test":
                print(f"Testing {name}", flush=True)
            if execute(folder, manifest, action):
                failed = True
        except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
            print(f"{name}: {error}", file=sys.stderr)
            failed = True
    if not checked and not failed:
        print("No matching projects configured.", file=sys.stderr)
        return 1
    return int(failed)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
