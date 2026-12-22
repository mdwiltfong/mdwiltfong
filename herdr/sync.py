"""Apply the checked-out Herdr preferences locally. Requires Python 3.11+."""

import argparse
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time
import tomllib


ROOT = Path(__file__).resolve().parent
CONFIG = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")


def install(path, content, dry_run):
    if path.is_symlink():
        raise ValueError(f"Refusing to replace a symlink at {path}")
    if path.exists() and path.read_text(encoding="utf-8") == content:
        print(f"Already current: {path}")
        return
    if dry_run:
        print(f"Would update {path}")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    staged = tempfile.NamedTemporaryFile(dir=path.parent, delete=False)
    temp = Path(staged.name)
    try:
        with staged:
            staged.write(content.encode("utf-8"))
        if path.exists():
            backup = path.with_name(f"{path.name}.bak-{time.time_ns()}")
            shutil.copy2(path, backup)
            print(f"Backup: {backup}")
        temp.replace(path)
        print(f"Updated {path}")
    finally:
        temp.unlink(missing_ok=True)


def merge(local, managed):
    if not isinstance(local, dict) or not isinstance(managed, dict):
        raise ValueError("Expected a settings object. Check the configuration files.")
    result = local.copy()
    for key, value in managed.items():
        if isinstance(value, dict) and isinstance(local.get(key), dict):
            value = merge(local[key], value)
        result[key] = value
    return result


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def desktop(dry_run):
    home = Path(os.environ.get("HERDR_APP_HOME") or CONFIG / "herdr-app")
    source = ROOT / "desktop"
    layout = read_json(source / "layout.json")
    settings = read_json(source / "settings.json")
    keys = read_json(source / "keys.json")
    changes = {}
    for name, managed in [("settings.json", settings), ("keys.json", keys)]:
        path = home / name
        old = read_json(path) if path.exists() else {}
        updated = merge(old, managed)
        if old != updated:
            changes[path] = json.dumps(updated, indent=2, ensure_ascii=False) + "\n"

    app = shutil.which("herdr-app")
    if not app and os.name == "nt" and os.environ.get("LOCALAPPDATA"):
        app = Path(os.environ["LOCALAPPDATA"]) / "Programs/herdr-app/herdr-app.exe"

    def call(*args):
        return subprocess.check_output([app, *args], timeout=40)

    if not dry_run:
        if not app or not Path(app).is_file():
            raise ValueError("Open Herdr desktop and put herdr-app on PATH.")
        status = json.loads(call("status"))  # Require an open window before writing.
    for path, content in changes.items():
        install(path, content, dry_run)
    if not changes:
        print(f"Preferences already current in {home}")
    print(f"Layout: {layout['name']}, sidebar {layout['sidebar_px']} px, panel {layout['panel_px']} px")
    if dry_run:
        return
    # Herdr owns the shipped layout and its saved state. Use its commands.
    if status["layout"] != layout["name"]:
        call("do", "layout.switch", "--name", layout["name"])
        if json.loads(call("status"))["layout"] != layout["name"]:
            raise ValueError("Herdr could not switch to the requested layout.")
    for theme in settings["theme"].values():
        call("do", "app.theme", "--name", theme)
    call("do", "layout.show", "--id", "sidebar")
    call("do", "layout.hide", "--id", "sheet-left-margin")
    for node in ("sidebar", "panel"):
        call("do", "layout.resize", "--id", node, "--px", str(layout[node + "_px"]))
    time.sleep(1)  # Allow the app's file watcher to reload settings and shortcuts.
    for name in ("settings.error", "keys.error", "layout.error"):
        if (home / name).exists():
            raise ValueError(f"Herdr reported a problem. Check {home / name}")
    if json.loads(call("status"))["zoom"] != settings["zoom"]:
        raise ValueError("Herdr has not picked up the requested zoom. Check settings.json.")


def update_theme(text, theme):
    """Change simple [theme] entries and verify every unrelated TOML value."""
    before = tomllib.loads(text)
    expected = merge(before, {"theme": theme})
    if before == expected:
        return text
    lines = text.splitlines(keepends=True)
    start = next((i for i, line in enumerate(lines)
                  if line.partition("#")[0].strip() == "[theme]"), None)
    if start is None:
        lines.append("\n[theme]\n")
        start = len(lines) - 1
    end = next((i for i in range(start + 1, len(lines))
                if lines[i].lstrip().startswith("[")), len(lines))
    for key, value in theme.items():
        entry = f"{key} = {json.dumps(value)}\n"
        for i in range(start + 1, end):
            if re.match(rf"\s*{re.escape(key)}\s*=", lines[i]):
                lines[i] = entry
                break
        else:
            if not lines[start].endswith("\n"):
                lines[start] += "\n"
            lines.insert(start + 1, entry)
            end += 1
    result = "".join(lines)
    if tomllib.loads(result) != expected:
        raise ValueError("Cannot safely merge this TOML. No changes made.")
    return result


def tui(dry_run):
    path = Path(os.environ.get("HERDR_CONFIG_PATH") or CONFIG / "herdr/config.toml")
    content = (ROOT / "tui/config.toml").read_text(encoding="utf-8")
    if path.exists() and path.stat().st_size:
        content = update_theme(path.read_text(encoding="utf-8"), tomllib.loads(content)["theme"])
    binary = shutil.which("herdr") or Path.home() / ".local/bin/herdr"
    with tempfile.TemporaryDirectory() as folder:
        candidate = Path(folder) / "config.toml"
        candidate.write_text(content, encoding="utf-8")
        subprocess.run([binary, "config", "check"], check=True,
                       env={**os.environ, "HERDR_CONFIG_PATH": str(candidate)})
    install(path, content, dry_run)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", choices=["desktop", "tui"])
    parser.add_argument("--dry-run", action="store_true", help="Preview without applying changes")
    args = parser.parse_args()
    try:
        (desktop if args.target == "desktop" else tui)(args.dry_run)
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        parser.exit(1, f"Herdr sync failed: {error}\n")
