"""Exercise the toolkit in a disposable workspace, never in the example projects."""
import json
import shutil
import socket
import subprocess
import sys
from pathlib import Path

import pytest

import run
from scripts import ports

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = json.loads((ROOT / "orchestrator/workflow.json").read_text(encoding="utf-8"))


def cli(root, *args, success=True):
    result = subprocess.run(
        [sys.executable, *args], cwd=root, stdin=subprocess.DEVNULL,
        capture_output=True, text=True, timeout=20,
    )
    assert (result.returncode == 0) == success, result.stdout + result.stderr
    return result.stdout + result.stderr


@pytest.fixture
def project(tmp_path):
    for name in ("run.py", "scripts/new_project.py", "scripts/checkpoint.py", "scripts/ports.py", "orchestrator/workflow.json"):
        target = tmp_path / name
        target.parent.mkdir(exist_ok=True)
        shutil.copyfile(ROOT / name, target)
    (tmp_path / "idea.md").write_text("Track books on a shelf.", encoding="utf-8")
    cli(tmp_path, "scripts/new_project.py", "--name", "Book Shelf", "--requirement", "idea.md")
    return tmp_path / "projects/book-shelf"


def phase(project, number, *args, success=True):
    return cli(project.parents[1], "scripts/checkpoint.py", project.name, str(number), *args, success=success)


def configure(project, **runtime):
    config = project / "project.json"
    manifest = json.loads(config.read_text(encoding="utf-8"))
    manifest["runtime"] = runtime
    config.write_text(json.dumps(manifest), encoding="utf-8")


def saved_port(project):
    return json.loads((project / "project.json").read_text(encoding="utf-8"))["runtime"].get("port")


def test_guided_progress_and_resume(project):
    root = project.parents[1]
    state = project / "state.json"
    original = state.read_bytes()
    assert "not started" in cli(root, "run.py", "status", project.name)
    cli(root, "scripts/new_project.py", "--name", "Book Shelf", "--requirement", "idea.md", success=False)
    phase(project, 2, "start", success=False)
    assert state.read_bytes() == original

    for step in WORKFLOW["phases"]:
        number = step["id"]
        phase(project, number, "start")
        phase(project, number, "start", success=False)
        phase(project, number, "submit", success=False)
        if step["name"] == "implementation":
            (project / "app/books.py").write_text("print('books')", encoding="utf-8")
            configure(project, run=["python", "books.py", "{port}"])
            assert saved_port(project) is None
        report = project / "artifacts" / step["artifact"]
        report.write_text("- **Status:** draft\n- **Approver:** PENDING\n", encoding="utf-8")
        phase(project, number, "submit")
        if step["name"] == "implementation":
            assert saved_port(project) >= 8000
        assert "awaiting approval" in cli(root, "run.py", "status")
        result = phase(project, number, "approve")
        assert "**Status:** approved" in report.read_text(encoding="utf-8")
        if number == WORKFLOW["controls"]["pause_after_phase"]:
            assert "paused" in result
    assert "All phases approved" in result
    phase(project, number, "start", success=False)


def test_revisions_are_limited(project):
    phase(project, 1, "start")
    (project / "artifacts/requirements.md").write_text("Track books", encoding="utf-8")
    phase(project, 1, "submit")
    phase(project, 2, "start", success=False)
    phase(project, 1, "revise", success=False)
    for _ in range(WORKFLOW["controls"]["max_retries_per_phase"] - 1):
        phase(project, 1, "revise", "Clarify titles")
        phase(project, 1, "submit")
    assert "escalated" in phase(project, 1, "revise", "More changes")
    phase(project, 1, "approve", success=False)


def test_checkpoint_mismatch_and_rejection(project):
    phase(project, 1, "start")
    report = project / "artifacts/requirements.md"
    report.write_text("Track books", encoding="utf-8")
    phase(project, 1, "submit")
    report.unlink()
    assert "requirements.md" in phase(project, 1, "approve", success=False)
    report.write_text("Track books", encoding="utf-8")
    assert "rejected" in phase(project, 1, "reject")
    phase(project, 2, "start", success=False)


def test_unrecorded_implementation_requires_review(project):
    (project / "app/books.py").write_text("print('books')", encoding="utf-8")
    state = project / "state.json"
    before = state.read_bytes()
    assert "before implementation" in cli(project.parents[1], "run.py", "status", success=False)
    assert state.read_bytes() == before


def test_missing_dependencies_are_not_installed_without_consent(project):
    configure(project, run=["python", "books.py"], run_requirements="requirements.txt")
    (project / "app/requirements.txt").write_text("book-shelf-fixture==0.0.0", encoding="utf-8")
    assert "Installation skipped" in cli(project.parents[1], "run.py", project.name, success=False)


def test_configured_launcher_and_exit_codes(project):
    root = project.parents[1]
    assert "No run command" in cli(root, "run.py", project.name, success=False)
    configure(project, run=["python", "books.py", "{port}"], test=["python", "books.py", "check"])
    program = project / "app/books.py"
    program.write_text("import sys\nprint('Shelf:', sys.argv[1])", encoding="utf-8")
    assert "Shelf: check" in cli(root, "run.py", "test", project.name)
    assert saved_port(project) is None
    output = cli(root, "run.py", project.name)
    assert f"Shelf: {saved_port(project)}" in output
    assert f"127.0.0.1:{saved_port(project)}/" in output
    program.write_text("raise SystemExit(1)", encoding="utf-8")
    cli(root, "run.py", "test", success=False)


def test_sequential_ports_skip_stopped_apps_and_busy_ports(project, monkeypatch):
    root = project.parents[1]
    monkeypatch.setattr(ports, "can_bind", lambda port: port != 8004)
    for index, expected in enumerate([8000, 8001, 8002, 8003, 8005]):
        name = f"web-{index}"
        cli(root, "scripts/new_project.py", "--name", name, "--requirement", "idea.md")
        web = project.parent / name
        configure(web, run=["server", "--port", "{port}"])
        assert ports.assign_port(web) == saved_port(web) == expected
        assert run.launch_port(web) == expected
    configure(project, run=["python", "books.py"])
    assert ports.assign_port(project) is None
    assert saved_port(project) is None


def test_busy_port_uses_temporary_alternative_and_keeps_preference(project):
    with socket.socket() as busy:
        busy.bind(("127.0.0.1", 0))
        busy.listen()
        port = busy.getsockname()[1]
        configure(project, port=port, run=["python", "books.py", "{port}"])
        (project / "app/books.py").write_text("import sys\nprint('Shelf:', sys.argv[1])", encoding="utf-8")
        output = cli(project.parents[1], "run.py", project.name)
        assert "Using temporary port" in output
        assert f"Shelf: {port}\n" not in output
        assert saved_port(project) == port
    assert run.launch_port(project) == port


def test_duplicate_assignment_can_be_declined(project, monkeypatch):
    cli(project.parents[1], "scripts/new_project.py", "--name", "Other", "--requirement", "idea.md")
    for folder in (project, project.parent / "other"):
        configure(folder, port=8000, run=["server", "{port}"])
    monkeypatch.setattr(sys.stdin, "isatty", lambda: True)
    monkeypatch.setattr("builtins.input", lambda prompt: "n")
    with pytest.raises(ValueError, match="Startup cancelled"):
        run.launch_port(project)
    assert saved_port(project) == 8000
