import json
import os
import subprocess
import sys
from pathlib import Path


def test_scan_command_emits_json_inventory(tmp_path: Path) -> None:
    (tmp_path / "hello.txt").write_text("hello")
    project_root = Path(__file__).parents[1]
    environment = {**os.environ, "PYTHONPATH": str(project_root / "src")}

    completed = subprocess.run(
        [sys.executable, "-m", "ofi", "scan", str(tmp_path)],
        check=False,
        capture_output=True,
        text=True,
        env=environment,
    )

    assert completed.returncode == 0
    payload = json.loads(completed.stdout)
    assert payload["completed"] is True
    assert payload["files_scanned"] == 1
    assert payload["files"][0]["relative_path"] == "hello.txt"
    assert completed.stderr == ""
