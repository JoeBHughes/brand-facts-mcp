"""Adds the brand-facts server to Claude Desktop's config file.

Run it once: py setup_claude_desktop.py
It backs up your current config first, keeps every server already in it and
adds this one with the full paths filled in. Then restart Claude Desktop.
"""

import json
import os
import shutil
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent

if sys.platform == "win32":
        # Newer Windows installs keep settings under LOCALAPPDATA\Claude-Data\<id>.
    found = sorted((Path(os.environ["LOCALAPPDATA"]) / "Claude-Data").glob("*/claude_desktop_config.json"))
    config = found[0] if found else Path(os.environ["APPDATA"]) / "Claude" / "claude_desktop_config.json"
elif sys.platform == "darwin":
    config = Path.home() / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json"
else:
    config = Path.home() / ".config" / "Claude" / "claude_desktop_config.json"

data = {}
if config.exists():
    text = config.read_text(encoding="utf-8").strip()
    if text:
        data = json.loads(text)
    backup = config.with_name(f"claude_desktop_config.backup-{datetime.now():%Y%m%d-%H%M%S}.json")
    shutil.copy(config, backup)
    print(f"Backed up your current config to {backup}")
else:
    config.parent.mkdir(parents=True, exist_ok=True)

data.setdefault("mcpServers", {})["brand-facts"] = {
    "command": sys.executable,
    "args": [str(HERE / "server.py")],
}
config.write_text(json.dumps(data, indent=2), encoding="utf-8")
print(f"Added brand-facts to {config}")
print("Now quit Claude Desktop completely and open it again.")
