from __future__ import annotations

import subprocess
import sys
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent
TASK_NAME = "Countdown Wallpaper Daily Update"


def pythonw_path() -> Path:
    python_path = Path(sys.executable)
    candidate = python_path.with_name("pythonw.exe")
    if candidate.exists():
        return candidate
    return python_path


def task_command() -> tuple[str, str]:
    return str(pythonw_path()), str(BASE_DIR / "main.py")


def validate_time(time_text: str) -> str:
    parts = time_text.split(":")
    if len(parts) != 2:
        raise ValueError("Daily time must use HH:MM format, for example 08:00.")

    hour = int(parts[0])
    minute = int(parts[1])
    if not 0 <= hour <= 23 or not 0 <= minute <= 59:
        raise ValueError("Daily time must be between 00:00 and 23:59.")

    return f"{hour:02d}:{minute:02d}"


def install_daily_task(time_text: str = "08:00") -> subprocess.CompletedProcess:
    time_text = validate_time(time_text)
    python_exe, script_path = task_command()
    task_run = f'"{python_exe}" "{script_path}" --scheduled'

    remove_daily_task()
    return subprocess.run(
        [
            "schtasks",
            "/Create",
            "/TN",
            TASK_NAME,
            "/TR",
            task_run,
            "/SC",
            "DAILY",
            "/ST",
            time_text,
            "/F",
        ],
        capture_output=True,
        text=True,
        check=False,
    )


def remove_daily_task() -> subprocess.CompletedProcess:
    return subprocess.run(
        ["schtasks", "/Delete", "/TN", TASK_NAME, "/F"],
        capture_output=True,
        text=True,
        check=False,
    )


def task_status() -> subprocess.CompletedProcess:
    return subprocess.run(
        ["schtasks", "/Query", "/TN", TASK_NAME],
        capture_output=True,
        text=True,
        check=False,
    )


def is_task_installed() -> bool:
    return task_status().returncode == 0


def main() -> None:
    if len(sys.argv) < 2:
        print("Usage: python scheduler.py install 08:00 | remove | status")
        raise SystemExit(2)

    command = sys.argv[1].lower()
    if command == "install":
        time_text = sys.argv[2] if len(sys.argv) > 2 else "08:00"
        result = install_daily_task(time_text)
    elif command == "remove":
        result = remove_daily_task()
    elif command == "status":
        result = task_status()
        if result.returncode != 0:
            print("Daily auto-update is not installed.")
            raise SystemExit(1)
    else:
        print(f"Unknown command: {command}")
        raise SystemExit(2)

    output = (result.stdout or result.stderr).strip()
    if output:
        print(output)
    raise SystemExit(result.returncode)


if __name__ == "__main__":
    main()
