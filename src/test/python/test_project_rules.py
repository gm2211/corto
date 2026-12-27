"""architecture: the Ruff banned-api rule keeps Raspberry Pi libraries inside the hardware drivers."""
import pathlib
import shutil
import subprocess
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[3]
FIXTURE = "import board\nfrom ioexpander.servo import Servo\nimport RPi.GPIO as gpio\n"


def ruff(path):
    exe = shutil.which("ruff") or str(pathlib.Path(sys.executable).with_name("ruff"))
    return subprocess.run([exe, "check", "--no-cache", "--select", "TID251", "--stdin-filename", path, "-"],
                          input=FIXTURE, capture_output=True, text=True, cwd=ROOT)


@pytest.mark.parametrize("path", ["src/main/python/boat/navigation/navigator.py",
                                  "src/main/python/api/objects/units/percent.py",
                                  "src/main/python/boat/comms/command_receiver.py"])
def test_hardware_imports_outside_drivers_fail_the_lint(path):
    result = ruff(path)
    assert result.returncode == 1, result.stdout + result.stderr
    assert "Only hardware drivers touch the Raspberry Pi" in result.stdout


@pytest.mark.parametrize("path", ["src/main/python/lora/radio.py", "src/main/python/transmitter/boat_remote.py",
                                  "src/main/python/boat/controls/servos_controller.py"])
def test_hardware_imports_in_drivers_pass_the_lint(path):
    result = ruff(path)
    assert result.returncode == 0, result.stdout + result.stderr
