import subprocess
import sys
from pathlib import Path

import robonex_sdk_py


def test_package_exports_resolve():
    assert robonex_sdk_py.__version__
    for name in robonex_sdk_py.__all__:
        assert hasattr(robonex_sdk_py, name), name


def _probe(body):
    return subprocess.run(
        [sys.executable, "-c", "import sys\nsys.modules['can'] = None\n" + body],
        capture_output=True,
        text=True,
        cwd=Path(__file__).resolve().parents[1],
    )


def test_core_package_imports_without_python_can():
    result = _probe("import robonex_sdk_py\nprint(robonex_sdk_py.__version__)")
    assert result.returncode == 0, result.stderr
    assert result.stdout.strip()


def test_pyproject_version_matches_the_package():
    pyproject = (Path(__file__).resolve().parents[1] / "pyproject.toml").read_text()
    declared = [
        line.split("=", 1)[1].strip().strip('"')
        for line in pyproject.splitlines()
        if line.startswith("version =")
    ]
    assert declared == [robonex_sdk_py.__version__]


def test_new_names_are_exported():
    for name in ("stop_limit_for", "exceeds_stop_limit", "joint_limit_for", "get_robot", "VER3"):
        assert name in robonex_sdk_py.__all__ and hasattr(robonex_sdk_py, name)


def test_sdk_3_4_names_are_exported():
    for name in ("CAN_BITRATE", "SPINNING_RATED_TORQUE", "MOTOR_BY_HARDWARE_NAME", "HARDWARE_NAME_ALIASES"):
        assert name in robonex_sdk_py.__all__ and hasattr(robonex_sdk_py, name)
